from __future__ import annotations

import os
import re
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import TypedDict

from langgraph.graph import END, START, StateGraph
from langsmith import tracing_context

from .filename_embeddings import FilenameEmbeddings
from .library import (
    Cancelled, Candidate, Document, Passage, check, copy_to_desktop, desktop_path,
    FILENAME_RESULT_LIMIT, evidence, file_search_order, find_on_drives, query_has_filename, read_doc, scan, search_filenames, verify,
)

ACTIONS = (
    "걷기", "뛰기", "점프", "앉기", "웅크려 잠들기", "기지개", "하품", "세수", "간식 먹기", "물 마시기",
    "활짝 웃기", "놀라기", "삐져서 등 돌리기", "부끄러워 얼굴 가리기", "눈물 닦기", "손 흔들기", "하이파이브",
    "끄덕이기", "고개 갸웃하기", "응원하기", "공 굴리기", "상자에 숨기", "나비 쫓기", "비눗방울 터뜨리기",
    "꼬리 쫓기", "엉덩이춤", "문워크", "박수 춤", "북 치기", "공연 끝 인사", "아이콘 툭 치기",
    "머리에 올리기", "아이콘 위에 앉기", "뒤에 숨기기", "제자리로 돌려놓기", "말풍선 대답", "귀 쫑긋",
    "하트 위로", "집중 시간에 책 읽기", "미션 완료 폭죽",
    "꽃향기 킁킁", "소리 쪽으로 귀 돌리기", "반딧불 따라보기", "돋보기 들여다보기", "커튼 뒤에서 빼꼼",
    "별자리 바라보기", "종이비행기 날리기", "종이배 띄우기", "털실 풀기", "도미노 쓰러뜨리기",
    "팽이 돌리기", "연 날리기", "한쪽 눈 윙크", "장난스럽게 메롱", "볼 빵빵하게 부풀리기",
    "조용히 쉿", "생각하다 번뜩", "못 본 척 곁눈질", "실로폰 두드리기", "사진 찍기",
    "화분에 물 주기", "봉투 열기", "작은 등 켜기", "우산 펼치기", "앞발 접고 식빵 자세",
    "옆으로 데굴", "깜짝 뒤로 한 발", "낮은 턱에서 내려오기", "발끝으로 살짝 일어서기", "담요 끌어 덮기",
)
ALIASES = {
    "춤춰": 26, "춤추": 26, "인사해": 30, "돌려주": 35, "돌려놔": 35, "걷자": 1,
    "걸어": 1, "달려": 2, "앉아": 4, "자자": 5, "간식": 9, "힘들": 38, "위로": 38,
    "놀자": 21, "책 읽어": 39, "하이파이브": 17, "수고": 38, "꼬리잡기": 25, "꼬리 잡기": 25,
    "하이 파이브": 17, "꼬리 잡아": 25, "손을 흔들": 16, "하트 보내": 38, "얼굴을 닦아": 8,
}
REFERENCE = re.compile(r"(그|이|저)\s*(?:파일|자료|문서|발표\s*자료)|방금\s*(?:고른|선택한|가져온)")
QUESTION = re.compile(r"어떻게|무엇|뭐야|뭔가|몇\s*명|요약|핵심\s*내용|내용.*알려|설명해|질문|어떤|무슨|왜")
FILE_VERB = re.compile(r"가져\s*(?:와|다\s*(?:줘|주세요|줄래)|오|다오)|복사\s*(?:해(?:\s*(?:줘|주세요|줄래))?|하기)|찾아\s*(?:줘|봐|주세요|줄래)|찾기$|검색\s*(?:해(?:\s*(?:줘|주세요|줄래))?|하기|$)")


@dataclass(frozen=True)
class Command:
    kind: str
    query: str = ""
    refer: bool = False
    actions: tuple[int, ...] = ()


@dataclass(frozen=True)
class Result:
    kind: str
    message: str
    doc: Document | None = None
    path: Path | None = None
    candidates: tuple[Candidate, ...] = ()
    passages: tuple[Passage, ...] = ()
    actions: tuple[int, ...] = ()
    has_more: bool = False
    offset: int = 0
    search_order: str = "name"


def cat_speech(message):
    text = message.rstrip().rstrip(".!?。？！")
    if not text or text.endswith("냥"):
        return text
    text = re.sub(r"\s*주세요$", " 달라", text)
    text = re.sub(r"(?:아|어)요$", "다", text)
    text = re.sub(r"해요$", "한다", text)
    text = re.sub(r"이에요$", "이다", text)
    text = re.sub(r"예요$", "다", text)
    return text.removesuffix("요") + "냥"


def parse(text, shortcuts=None):
    text = text.strip(" \t?!。？！").rstrip(".").rstrip()
    if shortcuts and text in shortcuts and shortcuts[text] != text:
        return parse(shortcuts[text])
    from .i18n import local_command
    localized = local_command(text, ACTIONS)
    if localized:
        kind, query, actions = localized
        return Command(kind, query, actions=actions)
    filename = text.strip('"“”')
    if query_has_filename(filename):
        return Command("find", filename)
    refer = bool(REFERENCE.search(text))
    if "바로가기" in text:
        kind = "shortcut"
        tail = r"(?:있는\s*)?바로가기.*"
    elif re.search(r"폴더\s*(?:열|보여)|있는\s*곳\s*열", text):
        kind, tail = "folder", r"(?:있는\s*)?(?:폴더|곳)\s*(?:열|보여).*"
    elif re.search(r"(?:경로|주소)\s*(?:를\s*)?(?:알려|보여|복사)|^(?:경로|주소)$", text):
        kind, tail = "path", r"(?:(?:파일|자료)\s*)?(?:경로|주소).*"
    elif (QUESTION.search(text) or (refer and re.search(r"결론|요점|정리해", text))) and not FILE_VERB.search(text) and (refer or not text.startswith("모루야")):
        return Command("question", text, refer)
    elif match := FILE_VERB.search(text):
        kind, tail = ("find" if re.search(r"찾|검색", match[0]) else "copy"), FILE_VERB.pattern + ".*"
    else:
        matches = [(match.start(), -len(term), action) for term, action in (
            list(ALIASES.items()) + [(label, index) for index, label in enumerate(ACTIONS, 1)]
        ) for match in re.finditer(re.escape(term), text)]
        actions_in_order = []
        end = -1
        for start, negative_length, action in sorted(matches):
            if start < end:
                continue
            actions_in_order.append(action)
            end = start - negative_length
        actions = tuple(dict.fromkeys(actions_in_order))
        if actions:
            return Command("action", text, actions=actions)
        if text in {"안녕", "안녕하세요", "모루야", "안녕 모루"}:
            return Command("greet", text)
        return Command("chat", text[3:].strip(" ,.。")) if text.startswith(("모루야 ", "모루야,", "모루야.", "모루야。")) else Command("find", text)
    query = re.sub(tail, "", text).strip().strip("“”\"")
    query = re.sub(r"^모루야[\s,.。]+", "", query)
    query = re.sub(r"(?<=\s)(?:좀|부탁해)$", "", query).strip()
    query = re.sub(
        r"(\.[a-zA-Z0-9]{1,12})(?:을|를)$", r"\1", query
    )
    query = re.sub(r"(자료|보고서|문서|파일|계획서|사진|영상)(?:을|를)$", r"\1", query)
    query = re.sub(r"^(?:내\s*)?(?:파일|문서|자료)\s+([^\s])", r"\1", query)
    return Command(kind, "" if refer or query in {"파일", "자료", "문서"} else query, refer)


def shortcut(source):
    desktop = desktop_path()
    for n in range(1, 10000):
        suffix = "" if n == 1 else f" ({n})"
        link = desktop / f"{source.stem}{suffix}.lnk"
        if link.exists():
            continue
        script = """
        if (Test-Path -LiteralPath $env:MORU_LINK) { exit 12 }
        $ErrorActionPreference = 'Stop'
        $s = (New-Object -ComObject WScript.Shell).CreateShortcut($env:MORU_LINK)
        $s.TargetPath = $env:MORU_SOURCE
        $s.Save()
        """
        result = subprocess.run(["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", script],
                                env={**os.environ, "MORU_LINK": str(link), "MORU_SOURCE": str(source)},
                                capture_output=True, timeout=15,
                                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        if result.returncode == 12:
            continue
        if result.returncode or not link.is_file():
            raise OSError("Windows 바로가기 생성 실패")
        return link
    raise OSError("사용 가능한 바로가기 이름을 찾지 못했습니다.")


class GraphState(TypedDict, total=False):
    text: str
    command: Command
    selected: Document | None
    current: Document | None
    docs: dict
    roots: tuple
    cancel: object
    shortcuts: dict
    result: Result
    progress: object
    drives: tuple
    excluded: tuple
    fresh_roots: tuple
    filename_embeddings: FilenameEmbeddings | None
    seen_paths: frozenset[Path]
    search_order: str
    force_choice: bool


def interpret(state):
    return {"command": state.get("command") or parse(state["text"], state.get("shortcuts"))}


def route(state):
    command = state["command"]
    if command.kind in {"action", "greet", "chat"}:
        return "pet"
    if state.get("selected") or (not state.get("force_choice") and state.get("current")
                                 and (command.refer or not command.query or command.kind == "question")):
        return "execute"
    return "retrieve"


def retrieve(state):
    command = state["command"]
    docs = state["docs"].values()
    seen = state.get("seen_paths", frozenset())
    order = state.get("search_order", "name")
    has_more = False
    if not command.query or command.refer or command.kind == "question":
        recent = sorted((Candidate(doc, None, 0) for doc in docs if doc.path not in seen),
                        key=lambda item: file_search_order(item, "size" if order == "size" else "date"))
        has_more = len(recent) > FILENAME_RESULT_LIMIT
        candidates = recent[:FILENAME_RESULT_LIMIT]
    else:
        limit = FILENAME_RESULT_LIMIT + 1
        options = dict(limit=limit, seen=seen, order=order)
        current_index = state.get("fresh_roots", ())
        if order != "name" and current_index:
            candidates = find_on_drives(command.query, current_index, (), state["cancel"], **options)
        else:
            candidates = search_filenames(docs, command.query, state["cancel"], **options)
        if (order != "name" or len(candidates) < limit) and state.get("drives"):
            if state.get("progress"):
                state["progress"]("broader")
            if order == "name" and (seen or not candidates or candidates[0].score < 100 or len(candidates) == FILENAME_RESULT_LIMIT):
                candidates += find_on_drives(command.query, current_index, (), state["cancel"], **options)
            candidates += find_on_drives(command.query, state["drives"], state.get("excluded", ()), state["cancel"], **options)
            merged = {item.doc.path: item for item in candidates}
            candidates = sorted(merged.values(), key=lambda item: file_search_order(item, order))
        has_more = len(candidates) > FILENAME_RESULT_LIMIT
        candidates = candidates[:FILENAME_RESULT_LIMIT]
        semantic = state.get("filename_embeddings")
        remaining = FILENAME_RESULT_LIMIT - len(candidates)
        if command.kind == "find" and order == "name" and remaining and semantic and not semantic.failed:
            if state.get("progress"):
                state["progress"]("semantic")
            indexed = state["docs"] or scan((), {}, state["cancel"], metadata_roots=state.get("fresh_roots", ()))
            candidates += semantic.search(indexed.values(), command.query,
                                          seen.union(item.doc.path for item in candidates), remaining, state["cancel"])
    check(state["cancel"])
    if not candidates:
        if seen:
            return {"result": Result("empty", "이 검색에서 더 찾은 파일은 없어요.")}
        return {"result": Result("empty", "찾은 파일이 없어요. 파일명의 일부나 확장자를 입력해 다시 찾아보세요.")}
    if len(candidates) > 1 or command.kind == "find" or seen or state.get("force_choice"):
        return {"result": Result("choice", f"파일명이 가까운 파일 {len(candidates)}개예요. 사용할 파일을 골라 주세요.",
                                 candidates=tuple(candidates), has_more=has_more, offset=len(seen), search_order=order)}
    return {"selected": candidates[0].doc}


def pet_reply(state):
    command = state["command"]
    if command.kind == "greet":
        return {"result": Result("pet", "안녕! 나 모루야. 필요한 게 있으면 편하게 말해 줘.", actions=(36,))}
    if command.kind == "chat":
        return {"result": Result("pet", "여기 있어. 찾을 파일이나 하고 싶은 놀이를 말해 줘.", actions=(36,))}
    message = "좋아! 바로 해 볼게."
    if 38 in command.actions:
        message = "고생했어. 잠깐 쉬어도 괜찮아. 옆에 있을게."
    elif command.actions == (3,):
        message = "좋아! 하나, 둘… 폴짝 뛴다냥"
    return {"result": Result("pet", message, actions=command.actions)}


def execute(state):
    command = state["command"]
    cancel = state["cancel"]
    doc = state.get("selected") or state["current"]
    try:
        check(cancel)
        path = verify(doc, state["roots"])
        if command.kind == "copy":
            if state.get("progress"):
                state["progress"]("copy")
            return {"result": Result("copied", "바탕화면에 복사했어요.", doc, copy_to_desktop(path, cancel))}
        if command.kind == "shortcut":
            return {"result": Result("shortcut", "바탕화면에 바로가기를 만들었어요.", doc, shortcut(path))}
        if command.kind == "folder":
            return {"result": Result("folder", "원본 파일의 폴더를 열었어요.", doc, path)}
        if command.kind == "path":
            return {"result": Result("path", "원본 파일 경로예요.", doc, path)}
        if command.kind == "question":
            doc = read_doc(path, cancel)
            passages = evidence(doc, command.query)
            if not passages:
                return {"result": Result("empty", doc.note or "이 자료에서 질문과 관련된 근거를 찾지 못했어요.", doc)}
            return {"result": Result("evidence", "자료에서 찾은 관련 근거예요.", doc, passages=passages)}
        return {"result": Result("selected", "이 파일을 현재 자료로 기억했어요.", doc, path)}
    except (OSError, subprocess.SubprocessError) as exc:
        return {"result": Result("error", f"파일 작업 실패 · {exc}")}


def build_graph():
    graph = StateGraph(GraphState)
    for name, fn in (("interpret", interpret), ("retrieve", retrieve), ("pet", pet_reply), ("execute", execute)):
        graph.add_node(name, fn)
    graph.add_edge(START, "interpret")
    graph.add_conditional_edges("interpret", route, {"retrieve": "retrieve", "pet": "pet", "execute": "execute"})
    graph.add_conditional_edges("retrieve", lambda s: END if s.get("result") else "execute",
                                {END: END, "execute": "execute"})
    graph.add_edge("pet", END)
    graph.add_edge("execute", END)
    return graph.compile()


def invoke(graph, state):
    with tracing_context(enabled=False):
        return graph.invoke(state)["result"]



