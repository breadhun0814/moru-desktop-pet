from __future__ import annotations

import ctypes
import os
import re
import shutil
import tempfile
import unicodedata
import uuid
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from heapq import nsmallest
from pathlib import Path
from threading import Event

from pypdf import PdfReader

TEXT_EXTENSIONS = {".pdf", ".txt"}
SEARCH_EXTENSIONS = TEXT_EXTENSIONS | {
    ".doc", ".docx", ".ppt", ".pptx", ".xls", ".xlsx", ".xlsm", ".hwp", ".hwpx", ".odt", ".ods", ".odp",
    ".csv", ".tsv", ".md", ".rtf", ".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg", ".heic",
    ".mp4", ".mov", ".mkv", ".avi", ".mp3", ".wav", ".flac", ".zip", ".7z", ".rar", ".lnk",
}
FILENAME_RESULT_LIMIT = 10
FILE_SEARCH_ORDERS = {"name": "이름 기준", "date": "수정 날짜 기준", "size": "용량 기준"}
SKIP_DIRECTORIES = {".git", ".venv", "node_modules", "__pycache__", ".cache", "appdata",
                    "$recycle.bin", "system volume information", ".codex", ".ollama", ".npm",
                    ".nuget", ".gradle", "site-packages"}
SYNONYMS = {
    "은행": "금융", "챗봇": "상담봇", "대화봇": "상담봇", "대화형": "상담봇",
    "퍼미션": "권한", "인가": "권한", "승인자": "승인", "역할": "권한",
    "업무분담": "권한", "담당자": "직원", "관리인": "관리자",
}
STOP = set("이 그 저 에서 자료 파일 내용 핵심 알려줘 어떻게 나눴어 무엇 뭐 관련 정리 요약 설명 해줘".split())


class Cancelled(Exception):
    pass


def check(cancel: Event):
    if cancel.is_set():
        raise Cancelled()


def normalize(value):
    return unicodedata.normalize("NFKC", str(value)).casefold()


def words(value):
    terms = set()
    for token in re.findall(r"[가-힣]+|[a-z]+|[0-9]+", normalize(value)):
        if token in STOP or len(token) < 2:
            continue
        token = re.sub(r"(에서는|으로는|에게는|에서|에게|으로|까지|만을|을|를|은|는|의|과|와)$", "", token)
        if token not in STOP and len(token) >= 2:
            terms.add(SYNONYMS.get(token, token))
    return terms


@dataclass(frozen=True)
class Passage:
    position: str
    text: str


@dataclass(frozen=True)
class Document:
    path: Path
    modified: int
    size: int
    passages: tuple[Passage, ...]
    note: str = ""


@dataclass(frozen=True)
class Candidate:
    doc: Document
    passage: Passage | None
    score: float
    semantic: bool = False


def blocks(text, label):
    result = []
    number = 0
    for paragraph in re.split(r"\n\s*\n", text):
        paragraph = re.sub(r"\s+", " ", paragraph).strip()
        while paragraph:
            split = paragraph.rfind(" ", 0, 540) if len(paragraph) > 540 else len(paragraph)
            split = split if split > 200 or len(paragraph) <= 540 else 540
            number += 1
            result.append(Passage(label.format(number), paragraph[:split]))
            paragraph = paragraph[split:].lstrip()
    return result


def read_doc(path, cancel):
    stat = path.stat()
    suffix = path.suffix.lower()
    passages = []
    note = ""
    try:
        if suffix == ".pdf":
            with path.open("rb") as stream:
                reader = PdfReader(stream)
                for page_no, page in enumerate(reader.pages, 1):
                    check(cancel)
                    passages.extend(blocks(page.extract_text() or "", f"{page_no}쪽 · 문단 {{}}"))
            if not passages:
                note = "읽을 수 있는 PDF 텍스트가 없습니다. 스캔 PDF는 파일명으로 검색합니다."
        elif suffix == ".txt":
            if stat.st_size > 32 * 1024 * 1024:
                raise ValueError("본문 색인 크기 한도 32 MB")
            raw = path.read_bytes()
            encoding = "utf-16" if raw.startswith((b"\xff\xfe", b"\xfe\xff")) else "utf-8-sig"
            try:
                content = raw.decode(encoding)
            except UnicodeDecodeError:
                content = raw.decode("cp949")
            passages.extend(blocks(content, "문단 {}"))
        else:
            note = "이 형식은 파일명으로 검색합니다."
    except Cancelled:
        raise
    except Exception as exc:
        passages.clear()
        note = f"본문 읽기 실패 ({type(exc).__name__})"
    return Document(path, stat.st_mtime_ns, stat.st_size, tuple(passages), note)


def scan(roots, previous, cancel, *, metadata_roots=()):
    found = {}
    parsed_roots = tuple(dict.fromkeys(root.resolve() for root in roots))
    for path in walk_files(parsed_roots, cancel):
        try:
            stat = path.stat()
            old = previous.get(path)
            found[path] = old if old and (old.modified, old.size) == (stat.st_mtime_ns, stat.st_size) else read_doc(path, cancel)
        except OSError:
            continue
    for path in walk_files(metadata_roots, cancel, excluded=parsed_roots):
        if path not in found:
            try:
                found[path] = file_entry(path)
            except OSError:
                continue
    return found


def walk_files(roots, cancel, *, excluded=(), matches=None):
    excluded = set(excluded)
    for root in dict.fromkeys(root.resolve() for root in roots):
        check(cancel)
        for folder, dirs, files in os.walk(root, followlinks=False):
            check(cancel)
            parent = Path(folder)
            if parent in excluded:
                dirs.clear()
                continue
            dirs[:] = [name for name in dirs if name.casefold() not in SKIP_DIRECTORIES
                       and (parent / name) not in excluded
                       and not (parent / name).is_symlink()
                       and not getattr(parent / name, "is_junction", lambda: False)()]
            for name in files:
                check(cancel)
                if name.startswith((".", "~$")) or (matches is not None and not matches(name)):
                    continue
                path = parent / name
                if not path.is_symlink():
                    yield path


def file_entry(path):
    stat = path.stat()
    return Document(path, stat.st_mtime_ns, stat.st_size, (),
                    "파일명으로 찾았어요. PDF·TXT는 선택한 뒤 본문을 볼 수 있어요.")


def compact(value):
    return "".join(char for char in normalize(value) if char.isalnum())


def name_match(terms, term_query, stem):
    matches = matching(terms, words(stem))
    name_flat = compact(stem)
    if len(terms) == 1 and len(next(iter(terms))) >= 3:
        composed = compact(term_query)
        matches = max(matches, int(bool(composed) and composed in name_flat))
    return matches


def matching(terms, target):
    return sum(any(term == word or (len(term) >= 2 and term in word)
                   for word in target) for term in terms)


def query_filters(query):
    query = normalize(query).strip()
    formats = "|".join(sorted((suffix[1:] for suffix in SEARCH_EXTENSIONS), key=len, reverse=True))
    extension_pattern = rf"(?:\.|\b)({formats})(?![a-z0-9])"
    extension = re.search(extension_pattern, query)
    dates = re.findall(r"\b(20\d{2})[-./](\d{1,2})[-./](\d{1,2})\b", query)
    term_query = re.sub(r"\b20\d{2}[-./]\d{1,2}[-./]\d{1,2}\b|최근|오늘|어제", "", query)
    term_query = re.sub(extension_pattern, "", term_query)
    terms = words(term_query)
    if len(terms) > 1:
        terms.discard("발표")
    return query, extension, dates, term_query, terms


def search(docs, query, vectors=None, mode="hybrid", cancel=None):
    query, extension, dates, term_query, terms = query_filters(query)
    docs = list(docs)
    exact_query = query.strip('"“”')
    exact = [Candidate(doc, None, 100.0) for doc in docs
             if normalize(doc.path.name) == exact_query or normalize(doc.path.stem) == exact_query]
    if exact and mode != "embedding":
        return sorted(exact, key=lambda item: str(item.doc.path).casefold())
    filter_only = not terms and bool(extension or dates or re.search(r"최근|오늘|어제", query))
    def eligible(doc):
        stamp = datetime.fromtimestamp(doc.modified / 1e9).date()
        if extension and doc.path.suffix.lower() != "." + extension[1]:
            return False
        if dates and (stamp.year, stamp.month, stamp.day) not in [tuple(map(int, d)) for d in dates]:
            return False
        if "어제" in query and stamp != date.today() - timedelta(days=1):
            return False
        if "오늘" in query and stamp != date.today():
            return False
        return True
    docs = [doc for doc in docs if eligible(doc)]
    semantic = vectors.query(query) if vectors and mode != "keyword" else {}
    ranked = []
    for doc in docs:
        if cancel:
            check(cancel)
        name = name_match(terms, term_query, doc.path.stem)
        snippets = [(matching(terms, words(passage.text)), passage) for passage in doc.passages]
        body, passage = max(snippets, key=lambda item: item[0], default=(0, None))
        sim, index = semantic.get(str(doc.path), (0.0, -1))
        if mode == "embedding":
            score = sim if sim >= 0.76 else 0.0
        else:
            score = 0.25 if filter_only else (2.0 * name + 1.4 * body) / max(len(terms), 1)
            if mode == "hybrid" and sim >= 0.76:
                score += 2.0 * (sim - 0.70)
        if score > 0:
            if "최근" in query:
                age = max(0, (date.today() - datetime.fromtimestamp(doc.modified / 1e9).date()).days)
                score += 0.35 / (1 + age / 14)
            if index >= 0 and (mode == "embedding" or not body):
                passage = doc.passages[index] if index < len(doc.passages) else None
            ranked.append(Candidate(doc, passage, score))
    return sorted(ranked, key=lambda item: (-item.score, str(item.doc.path).casefold()))[:8]


def filename_query(query):
    query = normalize(query).strip().strip('"“”')
    extension = ""
    if query_has_filename(query):
        query, extension = query.rsplit(".", 1)
        extension = "." + extension
    else:
        head, _, last = query.rpartition(" ")
        if "." + last.removeprefix(".") in SEARCH_EXTENSIONS or re.fullmatch(r"\.[a-z0-9]{1,12}", last):
            query, extension = head, "." + last.removeprefix(".")
    return query, extension


def filename_scorer(query):
    query, extension = filename_query(query)
    phrase = compact(query)
    terms = re.findall(r"[^\W_]+", query)

    def score(name):
        stem, suffix = os.path.splitext(name)
        if extension and normalize(suffix) != extension:
            return 0
        stem = normalize(stem)
        if phrase and stem == query:
            return 100
        if not phrase:
            return 1 if extension else 0
        flat = compact(stem)
        if phrase == flat:
            return 98
        if flat.startswith(phrase):
            return 90
        if phrase in flat:
            return 80
        matched = sum(term in flat for term in terms if len(term) > 1)
        return 60 * matched / len(terms) if matched else 0

    return score


def filename_order(item):
    return -item.score, normalize(item.doc.path.name), normalize(item.doc.path)


def file_search_order(item, order):
    if order == "date":
        return (-item.doc.modified, *filename_order(item))
    if order == "size":
        return (-item.doc.size, *filename_order(item))
    return filename_order(item)


def search_filenames(docs, query, cancel, *, limit=FILENAME_RESULT_LIMIT, seen=(), order="name"):
    score = filename_scorer(query)

    def candidates():
        for doc in docs:
            check(cancel)
            relevance = score(doc.path.name)
            if relevance and doc.path not in seen and doc.path.is_file():
                yield Candidate(doc, None, relevance)

    return nsmallest(limit, candidates(), key=lambda item: file_search_order(item, order))


def find_on_drives(query, drives, excluded, cancel, *, limit=FILENAME_RESULT_LIMIT, seen=(), order="name"):
    score = filename_scorer(query)

    def candidates():
        for path in walk_files(drives, cancel, excluded=excluded, matches=score):
            if path in seen:
                continue
            try:
                yield Candidate(file_entry(path), None, score(path.name))
            except OSError:
                continue

    return nsmallest(limit, candidates(), key=lambda item: file_search_order(item, order))


def query_has_filename(query):
    name = query.strip().strip('"“”')
    return bool(re.search(r"[\w)]\.[A-Za-z0-9]{1,12}$", name))


def evidence(doc, question):
    terms = words(question)
    if not terms or any(word in question for word in ("요약", "핵심 내용", "전체 내용")):
        return doc.passages[:3]
    ranked = sorted(doc.passages, key=lambda row: -matching(terms, words(row.text)))
    return tuple(row for row in ranked[:3] if matching(terms, words(row.text)) >= (2 if len(terms) >= 3 else 1))


def _guid_buffer(value):
    return ctypes.create_string_buffer(uuid.UUID(value).bytes_le)


def known_folder(folder_id):
    pointer = ctypes.c_wchar_p()
    guid = _guid_buffer(folder_id)
    result = ctypes.windll.shell32.SHGetKnownFolderPath(guid, 0, None, ctypes.byref(pointer))
    try:
        if result:
            raise OSError(f"Windows 기본 폴더 위치 조회 실패 (0x{result & 0xffffffff:08x})")
        return Path(pointer.value)
    finally:
        ctypes.windll.ole32.CoTaskMemFree(pointer)

def desktop_path():
    if os.name != "nt":
        return Path.home() / "Desktop"
    return known_folder("B4BFCC3A-DB2C-424C-B029-7FE99A87C641")


DOWNLOADS_FOLDER = "374DE290-123F-4565-9164-39C4925E467B"


def downloads_path():
    return known_folder(DOWNLOADS_FOLDER) if os.name == "nt" else Path.home() / "Downloads"


def personal_folders():
    locations = {
        "Desktop": "B4BFCC3A-DB2C-424C-B029-7FE99A87C641",
        "Documents": "FDD39AD0-238F-46AF-ADB4-6C85480369C7",
        "Downloads": DOWNLOADS_FOLDER,
        "Pictures": "33E28130-4E1E-4676-835A-98395C3BC3BB",
        "Music": "4BD8D571-6D19-48D3-BE97-422220080E43",
        "Videos": "18989B1D-99B5-455B-841C-AB7C74E4DDFC",
    }
    folders = []
    for name, identifier in locations.items():
        try:
            path = known_folder(identifier) if os.name == "nt" else Path.home() / name
        except OSError:
            continue
        if path.is_dir():
            folders.append(path.resolve())
    return tuple(dict.fromkeys(folders))


def local_drives():
    if os.name != "nt":
        return (Path.home().resolve(),)
    kernel = ctypes.windll.kernel32
    mask = kernel.GetLogicalDrives()
    fixed = tuple(Path(f"{chr(65 + bit)}:/") for bit in range(26)
                  if mask & (1 << bit) and kernel.GetDriveTypeW(f"{chr(65 + bit)}:\\") == 3)
    # Search the current user's home, without walking other Windows user profiles.
    return (Path.home().resolve(), *fixed)


def system_search_exclusions():
    if os.name != "nt":
        return ()
    system_drive = Path(os.environ.get("SystemDrive", "C:") + "/")
    return tuple(system_drive / name for name in
                 ("Windows", "Program Files", "Program Files (x86)", "ProgramData", "Users", "Recovery"))


def verify(doc, roots):
    path = doc.path.resolve(strict=True)
    if path != doc.path or not any(path.is_relative_to(root.resolve()) for root in roots):
        raise PermissionError("등록된 검색 폴더의 원본 파일이 아닙니다.")
    if not path.is_file():
        raise FileNotFoundError(path)
    return path


def copy_to_desktop(source, cancel, desktop=None):
    desktop = desktop or desktop_path()
    with tempfile.NamedTemporaryFile(prefix=".moru-", suffix=".tmp", dir=desktop, delete=False) as output:
        temporary = Path(output.name)
    try:
        with source.open("rb") as origin, temporary.open("wb") as output:
            while chunk := origin.read(1024 * 1024):
                check(cancel)
                output.write(chunk)
        shutil.copystat(source, temporary)
        for number in range(1, 10000):
            check(cancel)
            suffix = "" if number == 1 else f" ({number})"
            destination = desktop / f"{source.stem}{suffix}{source.suffix}"
            try:
                if os.name == "nt":
                    temporary.rename(destination)
                else:
                    os.link(temporary, destination)
                return destination
            except FileExistsError:
                continue
        raise OSError("사용 가능한 복사본 이름을 찾지 못했습니다.")
    finally:
        temporary.unlink(missing_ok=True)

