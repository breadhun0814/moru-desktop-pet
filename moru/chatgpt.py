"""Sign in with ChatGPT for a Windows desktop app."""
from __future__ import annotations

import base64
import ctypes
import hashlib
import json
import os
import secrets
import tempfile
import time
import webbrowser
from ctypes import wintypes
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from threading import RLock
from urllib.error import HTTPError, URLError
from urllib.parse import parse_qs, urlencode, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

from .library import check

AUTH = "https://auth.openai.com"
API = "https://api.openai.com/v1"
TOKEN = AUTH + "/api/accounts/oauth/token"
CALLBACK = "/auth/callback"
PLAN_SCOPE = "chatgpt.tokens.use.direct"
SCOPES = f"openid profile email offline_access resource.invoke {PLAN_SCOPE}"


class ChatGPTError(Exception):
    pass


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def request(url, *, form=None, payload=None, token=None):
    headers = {}
    data = None
    if form is not None:
        headers["Content-Type"] = "application/x-www-form-urlencoded"
        data = urlencode(form).encode()
    if payload is not None:
        headers["Content-Type"] = "application/json"
        headers["Accept"] = "text/event-stream"
        data = json.dumps(payload, ensure_ascii=False).encode()
    if token:
        headers["Authorization"] = "Bearer " + token
    try:
        return build_opener(NoRedirect()).open(Request(url, data, headers), timeout=20)
    except HTTPError as exc:
        status = exc.code
        exc.close()
        messages = {
            401: "ChatGPT 인증이 만료됐어요. 설정에서 다시 로그인해 주세요.",
            403: "이 계정이나 워크스페이스에서 ChatGPT 구독 연동을 사용할 수 없어요.",
            429: "ChatGPT 사용량 한도에 도달했어요. 잠시 뒤 다시 시도해 주세요.",
        }
        raise ChatGPTError(messages.get(status, f"ChatGPT 요청에 실패했어요 (HTTP {status}).")) from None
    except (URLError, OSError):
        raise ChatGPTError("ChatGPT에 연결할 수 없어요. 인터넷 연결을 확인해 주세요.") from None


def get_json(url, **kwargs):
    with request(url, **kwargs) as response:
        return json.load(response)


class Blob(ctypes.Structure):
    _fields_ = [("count", wintypes.DWORD), ("data", ctypes.c_void_p)]


def protect(data, decrypt=False):
    """Use Windows DPAPI, scoped to the current Windows user."""
    buffer = ctypes.create_string_buffer(data)
    source = Blob(len(data), ctypes.cast(buffer, ctypes.c_void_p))
    output = Blob()
    crypt = ctypes.WinDLL("crypt32", use_last_error=True)
    kernel = ctypes.WinDLL("kernel32")
    kernel.LocalFree.argtypes = [ctypes.c_void_p]
    kernel.LocalFree.restype = ctypes.c_void_p
    transform = crypt.CryptUnprotectData if decrypt else crypt.CryptProtectData
    transform.argtypes = [ctypes.POINTER(Blob), ctypes.c_void_p, ctypes.c_void_p,
                          ctypes.c_void_p, ctypes.c_void_p, wintypes.DWORD, ctypes.POINTER(Blob)]
    transform.restype = wintypes.BOOL
    if not transform(ctypes.byref(source), None, None, None, None, 1, ctypes.byref(output)):
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        return ctypes.string_at(output.data, output.count)
    finally:
        kernel.LocalFree(output.data)


def authorize(host_id, saved, cancel):
    try:
        import jwt
    except ImportError:
        raise ChatGPTError("ChatGPT 로그인에 필요한 패키지가 없어요. 모루 설치 스크립트를 다시 실행해 주세요.") from None

    state, nonce, verifier = (secrets.token_urlsafe(48) for _ in range(3))
    challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).decode().rstrip("=")
    callback = {}

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *_args):
            pass

        def setup(self):
            self.request.settimeout(3)
            super().setup()

        def do_GET(self):
            url = urlsplit(self.path)
            params = parse_qs(url.query)
            if url.path != CALLBACK or not secrets.compare_digest(params.get("state", [""])[0].encode(), state.encode()):
                self.send_error(404)
                return
            callback.update({key: values[0] for key, values in params.items()})
            message = "요청을 받았어요. 이 탭을 닫고 모루로 돌아가 주세요.".encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header("Content-Length", str(len(message)))
            self.end_headers()
            self.wfile.write(message)

    with HTTPServer(("127.0.0.1", 0), Handler) as listener:
        redirect_uri = f"http://127.0.0.1:{listener.server_port}{CALLBACK}"
        client_id = saved["client_id"] if saved else "dynamic_agent_client"
        args = dict(client_id=client_id, response_type="code", redirect_uri=redirect_uri, scope=SCOPES,
                    resource=API, state=state, nonce=nonce, ext_agent_host_id=host_id,
                    code_challenge=challenge, code_challenge_method="S256")
        if not saved:
            args["agent_name_hint"] = "Moru"
        elif saved.get("email"):
            args["login_hint"] = saved["email"]
        check(cancel)
        if not webbrowser.open(AUTH + "/api/accounts/authorize?" + urlencode(args)):
            raise ChatGPTError("기본 브라우저를 열 수 없어요.")
        deadline = time.monotonic() + 240
        listener.timeout = 0.25
        while not callback and time.monotonic() < deadline:
            check(cancel)
            listener.handle_request()
    check(cancel)
    if not callback:
        raise ChatGPTError("로그인 시간이 지났어요. 다시 연결해 주세요.")
    if callback.get("error") or not callback.get("code"):
        raise ChatGPTError("브라우저에서 ChatGPT 로그인 또는 구독 사용 승인이 완료되지 않았어요.")
    issued = callback.get("client_id", client_id)
    if not issued.startswith("oaiapp_") or (saved and issued != client_id):
        raise ChatGPTError("ChatGPT 계정 등록을 확인하지 못했어요.")
    tokens = get_json(TOKEN, form=dict(grant_type="authorization_code", client_id=issued,
                                      code=callback["code"], code_verifier=verifier,
                                      redirect_uri=redirect_uri, resource=API))
    if PLAN_SCOPE not in tokens.get("scope", "").split():
        raise ChatGPTError("ChatGPT 구독 사용 권한이 승인되지 않았어요.")
    try:
        key = jwt.PyJWKClient(AUTH + "/.well-known/jwks.json", timeout=10)
        identity = jwt.decode(tokens["id_token"], key.get_signing_key_from_jwt(tokens["id_token"]).key,
                              algorithms=["RS256"], audience=issued, issuer=AUTH,
                              options={"require": ["exp", "iss", "aud", "sub", "nonce"]})
        if identity["nonce"] != nonce or (saved and identity["sub"] != saved["subject"]):
            raise jwt.InvalidTokenError()
    except (jwt.PyJWTError, KeyError, TypeError):
        raise ChatGPTError("ChatGPT 로그인 응답의 계정 정보를 검증하지 못했어요.") from None
    return dict(client_id=issued, subject=identity["sub"], email=identity.get("email", ""),
                **session_tokens(tokens))


def session_tokens(tokens, previous=None):
    previous = previous or {}
    scopes = tokens.get("scope", previous.get("scope", ""))
    if PLAN_SCOPE not in scopes.split() or not tokens.get("access_token"):
        raise ChatGPTError("ChatGPT 구독 사용 권한을 다시 승인해 주세요.")
    return dict(access_token=tokens["access_token"],
                refresh_token=tokens.get("refresh_token") or previous.get("refresh_token", ""),
                scope=scopes, expires=time.time() + float(tokens.get("expires_in", 3600)))


class Subscription:
    def __init__(self, path: Path):
        self.path = path
        self.lock = RLock()
        try:
            self.data = json.loads(protect(path.read_bytes(), decrypt=True))
        except (OSError, ValueError):
            self.data = dict(active="", accounts={})

    def save(self):
        data = protect(json.dumps(self.data).encode())
        with tempfile.NamedTemporaryFile(dir=self.path.parent, delete=False) as file:
            temporary = Path(file.name)
        try:
            temporary.write_bytes(data)
            os.replace(temporary, self.path)
        finally:
            temporary.unlink(missing_ok=True)

    @property
    def active(self):
        return self.data["active"]

    def accounts(self):
        return [(key, f'{account["email"] or "ChatGPT 계정"} · {key[-6:]}')
                for key, account in self.data["accounts"].items()]

    def connected(self):
        return bool(self.data["accounts"].get(self.active, {}).get("access_token"))

    def connect(self, host_id, client_id, cancel):
        saved = self.data["accounts"].get(client_id)
        account = authorize(host_id, saved, cancel)
        check(cancel)
        with self.lock:
            key = account["client_id"]
            self.data["accounts"][key] = account
            self.data["active"] = key
            self.save()
        return key

    def disconnect(self, cancel):
        with self.lock:
            key = self.active
            if not key:
                return True
            account = self.data["accounts"][key]
            refresh = account.get("refresh_token")
            revoked = not refresh
            try:
                if refresh:
                    check(cancel)
                    discovery = get_json(AUTH + "/.well-known/openid-configuration")
                    revocation = discovery.get("revocation_endpoint", "")
                    if urlsplit(revocation).scheme == "https" and urlsplit(revocation).netloc == "auth.openai.com":
                        with request(revocation, form=dict(token=refresh, token_type_hint="refresh_token",
                                                           client_id=key)):
                            revoked = True
            except ChatGPTError:
                pass
            finally:
                for field in ("access_token", "refresh_token", "scope", "expires"):
                    account.pop(field, None)
                self.data["active"] = ""
                self.save()
            return revoked

    def token(self, account_id):
        with self.lock:
            account = self.data["accounts"].get(account_id, {})
            if account_id != self.active or not account.get("access_token"):
                raise ChatGPTError("설정에서 ChatGPT 계정을 먼저 연결해 주세요.")
            if account["expires"] <= time.time() + 60:
                if not account.get("refresh_token"):
                    raise ChatGPTError("ChatGPT 인증이 만료됐어요. 설정에서 다시 로그인해 주세요.")
                update = get_json(TOKEN, form=dict(grant_type="refresh_token", client_id=account_id,
                                                  refresh_token=account["refresh_token"], resource=API))
                account.update(session_tokens(update, account))
                self.save()
            return account["access_token"]

    def models(self, account_id, cancel):
        check(cancel)
        rows = get_json(API + "/models", token=self.token(account_id)).get("models", [])
        models = [(row["slug"], row["display_name"]) for row in rows if row.get("visibility") == "list"
                  and row.get("slug") and row.get("display_name")]
        if not models:
            raise ChatGPTError("이 ChatGPT 계정에서 고를 수 있는 모델이 없어요.")
        return models

    def answer(self, account_id, model, history, cancel):
        check(cancel)
        token = self.token(account_id)
        if not model:
            model = self.models(account_id, cancel)[0][0]
        check(cancel)
        payload = dict(model=model, store=False, stream=True, input=history,
                       instructions="너는 Windows 데스크톱의 회색 고양이 모루야. 짧고 친근한 한국어 냥체로 대답해. "
                                    "‘좋다냥’, ‘같이 해보자냥’처럼 모든 문장 끝을 냥으로 끝내.")
        with request(API + "/responses", payload=payload, token=token) as response:
            return completion(response, cancel)


def completion(response, cancel):
    parts, event_data = [], []
    for line in response:
        check(cancel)
        line = line.rstrip(b"\r\n")
        if line.startswith(b"data:"):
            event_data.append(line[5:].lstrip())
        if line or not event_data:
            continue
        event = json.loads(b"\n".join(event_data))
        event_data.clear()
        kind = event.get("type")
        if kind in {"response.output_text.delta", "response.refusal.delta"}:
            parts.append(event["delta"])
        elif kind == "response.completed":
            answer = "".join(parts).strip()
            if answer:
                return answer
            break
        elif kind in {"response.failed", "response.incomplete", "error"}:
            break
    raise ChatGPTError("ChatGPT 답변을 끝까지 받지 못했어요. 다시 시도해 주세요.")

