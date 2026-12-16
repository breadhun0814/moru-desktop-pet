import tempfile
import unittest
from pathlib import Path
from threading import Event
from unittest.mock import Mock, patch

from moru.dialogue import Command, build_graph, cat_speech, invoke, parse
from moru.library import Cancelled, Candidate, copy_to_desktop, evidence, scan, search

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


class MoruRegression(unittest.TestCase):
    def test_spoken_command_variations(self):
        self.assertEqual(parse("모루야. 발표 자료 찾아줘.").query, "발표 자료")
        self.assertEqual(parse("주간 보고서를 찾아줄래?").query, "주간 보고서")
        self.assertEqual(parse("모루야 손을 흔들어 줘.").actions, (16,))
        self.assertEqual(parse("그 문서에서 결론 세 가지를 알려 줄래?").kind, "question")
        self.assertEqual(parse("가을 찾아줘.").query, "가을")

    def setUp(self):
        self.cancel = Event()
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name).resolve()
        self.roots = (EXAMPLES, self.base / "registered")
        self.roots[1].mkdir()
        self.desktop = self.base / "desktop"
        self.desktop.mkdir()
        self.docs = scan(self.roots, {}, self.cancel)
        self.graph = build_graph()

    def invoke(self, text="", **extra):
        state = {"text": text, "docs": self.docs, "roots": self.roots, "cancel": self.cancel, **extra}
        return invoke(self.graph, state)

    def test_search_select_copy_and_followup(self):
        result = self.invoke("온결은행 찾아줘")
        self.assertEqual(result.kind, "choice")
        self.assertFalse(list(self.desktop.iterdir()))
        source = EXAMPLES / "온결은행_최종.pdf"
        doc = next(item.doc for item in result.candidates if item.doc.path == source)
        with patch("moru.library.desktop_path", return_value=self.desktop):
            selection = self.invoke(command=Command("copy"), selected=doc)
            repeated = self.invoke("그 파일 가져와", current=doc)
        self.assertEqual(selection.kind, "copied")
        self.assertEqual(selection.path.read_bytes(), source.read_bytes())
        self.assertEqual(repeated.path.name, "온결은행_최종 (2).pdf")
        result = self.invoke("이 자료에서 직원 권한을 어떻게 나눴어?", current=doc)
        self.assertEqual(result.kind, "evidence")
        self.assertTrue(any("2쪽" in p.position and "승인 관리자" in p.text for p in result.passages))
        self.assertEqual(self.invoke("그 파일 주소 알려줘", current=doc).path, source)

    def test_exact_duplicate_candidate_then_source_disappears(self):
        for name in ("a", "b"):
            parent = self.roots[1] / name
            parent.mkdir()
            (parent / "보고서.txt").write_text("예제 테스트", encoding="utf-8")
        self.docs = scan(self.roots, self.docs, self.cancel)
        result = self.invoke("보고서.txt 가져와")
        self.assertEqual(result.kind, "choice")
        self.assertEqual(len(result.candidates), 2)
        doc = result.candidates[0].doc
        doc.path.unlink()
        result = self.invoke(command=Command("copy"), selected=doc)
        self.assertEqual(result.kind, "error")
        self.assertFalse(list(self.desktop.iterdir()))

    def test_cancel_and_unwritable_destination_leave_source_intact(self):
        source = self.roots[1] / "example.txt"
        source.write_text("안녕하세요", encoding="utf-8")
        self.cancel.set()
        with self.assertRaises(Cancelled):
            copy_to_desktop(source, self.cancel, self.desktop)
        self.assertFalse(list(self.desktop.iterdir()))
        self.assertEqual(source.read_text(encoding="utf-8"), "안녕하세요")
        self.docs = scan(self.roots, self.docs, Event())
        self.cancel.clear()
        with patch("moru.library.desktop_path", return_value=self.base / "absent"):
            self.assertEqual(self.invoke("example.txt 가져와").kind, "error")

    def test_examples_and_supported_filters(self):
        results = search(self.docs.values(), "발표 자료")
        self.assertTrue(results)
        self.assertTrue(search(self.docs.values(), "pdf"))
        self.assertTrue(all(row.doc.path.suffix == ".pdf" for row in search(self.docs.values(), "은행 PDF")))
        self.assertEqual(self.invoke("바닷속 비단실쥐 찾기").kind, "empty")
        self.assertFalse(evidence(self.docs[EXAMPLES / "온결은행_최종.pdf"], "펭귄 먹이는 무엇이야"))

    def test_filename_results_exclude_body_and_limit_to_ten(self):
        root = self.roots[1]
        (root / "일기.txt").write_text("검증문구", encoding="utf-8")
        for index in range(12):
            (root / f"검증문구 {index:02}.txt").write_text("빈 내용", encoding="utf-8")
        (root / "검증문구.txt").write_text("빈 내용", encoding="utf-8")
        self.docs = scan(self.roots, self.docs, self.cancel)
        result = self.invoke("검증문구 찾아줘")
        names = [item.doc.path.name for item in result.candidates]
        self.assertEqual(len(names), 10)
        self.assertEqual(names[0], "검증문구.txt")
        self.assertNotIn("일기.txt", names)
        self.assertTrue(all(item.passage is None for item in result.candidates))
        self.assertTrue(result.has_more)
        seen = frozenset(item.doc.path for item in result.candidates)
        following = self.invoke("검증문구 찾아줘", seen_paths=seen)
        self.assertEqual([item.doc.path.name for item in following.candidates],
                         [f"검증문구 {index:02}.txt" for index in range(9, 12)])
        self.assertEqual(following.offset, 10)
        self.assertFalse(following.has_more)

    def test_local_document_evidence_and_cat_style(self):
        doc = self.docs[EXAMPLES / "온결은행_최종.pdf"]
        self.assertEqual(self.invoke("이 자료에서 직원 권한을 어떻게 나눴어?", current=doc).kind, "evidence")
        self.assertEqual(parse("모루야, 오늘 기분은 어때").query, "오늘 기분은 어때")
        self.assertEqual(parse("모루야, 온결은행 찾아줘").query, "온결은행")
        self.assertEqual(parse("간식 일지.txt").kind, "find")
        self.assertEqual(cat_speech("복사했어요."), "복사했다냥")

    def test_semantic_filename_matches_fill_after_literal_results(self):
        root = self.roots[1]
        exact = root / "슬라이드.txt"
        similar = root / "발표자료 최종.txt"
        for path in (exact, similar):
            path.write_text("테스트", encoding="utf-8")
        self.docs = scan(self.roots, self.docs, self.cancel)
        semantic = Mock(failed=False)
        semantic.search.return_value = [Candidate(self.docs[similar], None, .9, semantic=True)]
        result = self.invoke("슬라이드 찾아줘", filename_embeddings=semantic)
        self.assertEqual([item.doc.path for item in result.candidates], [exact, similar])
        self.assertEqual(semantic.search.call_args.args[2:4], ({exact}, 9))

        for number in range(9):
            (root / f"슬라이드 {number}.txt").write_text("테스트", encoding="utf-8")
        self.docs = scan(self.roots, self.docs, self.cancel)
        semantic.search.reset_mock()
        result = self.invoke("슬라이드 찾아줘", filename_embeddings=semantic)
        self.assertEqual(len(result.candidates), 10)
        semantic.search.assert_not_called()

    def test_compound_pet_action(self):
        self.assertEqual(parse("파일 돌려주고 춤춰").actions, (35, 26))


if __name__ == "__main__":
    unittest.main()

