import unittest

from moru.natural_speech import spoken_text


class SpokenTextTests(unittest.TestCase):
    def test_headings_and_lists_become_pauses(self):
        raw = "## 찾았어!\n필요했던 파일이 여기 있어냥.\n\n1. **파일 열기**\n2. 폴더 열기"
        self.assertEqual(
            spoken_text(raw),
            "찾았어!\n\n필요했던 파일이 여기 있어냥.\n\n파일 열기.\n\n폴더 열기.",
        )

    def test_keeps_filenames_and_link_labels(self):
        raw = "버전 1.3의 `plan_v2.pdf`와 [요약본](https://example.com/notes)을 찾았어냥."
        self.assertEqual(spoken_text(raw), "버전 1.3의 plan_v2.pdf와 요약본을 찾았어냥.")

    def test_skips_fenced_code(self):
        self.assertEqual(spoken_text("```python\nprint('test')\n```"), "")
        self.assertEqual(
            spoken_text("예제를 적어 뒀어냥.\n~~~py\na = 1\n~~~\n같이 볼까?"),
            "예제를 적어 뒀어냥.\n\n같이 볼까?",
        )
        self.assertEqual(spoken_text("첫 문장.\r\n```\r\ncode\r\n```\r\n---\r\n끝."), "첫 문장.\n\n끝.")
