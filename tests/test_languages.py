from pathlib import Path
from string import Formatter
import unittest
from moru import i18n, maltese, music
from moru.dialogue import ACTIONS, parse


class Languages(unittest.TestCase):
    def setUp(self):
        self.addCleanup(i18n.use, i18n.language)

    def test_catalog(self):
        for key, values in i18n._catalog.items():
            fields = lambda s: sorted(k for _, k, _, _ in Formatter().parse(s) if k)
            for translated in values.values():
                self.assertEqual(fields(key), fields(translated), key)
        required = set(ACTIONS) | set(music.NAMES) | set(maltese.NAMES.values())
        for character in maltese.NAMES:
            required.update(maltese.clips(character)[i]["title"] for i in range(1, 79))
        self.assertFalse(required.difference(i18n._catalog), required.difference(i18n._catalog))

    def test_commands_and_filenames(self):
        for code, term in (("en", "Jump"), ("ja", "ジャンプ"), ("zh", "跳跃"), ("ko", "점프")):
            i18n.use(code)
            self.assertEqual(parse(term).actions, (3,))
            self.assertEqual(parse("report.xlsx").query, "report.xlsx")
        i18n.use("invalid")
        self.assertEqual(i18n.language, "ko")

    def test_readme_links(self):
        root = Path(__file__).resolve().parents[1]
        for name in ("README.md", "README.en.md", "README.ja.md", "README.zh-CN.md"):
            readme = (root / name).read_text("utf-8-sig")
            for target in ("README.md", "README.en.md", "README.ja.md", "README.zh-CN.md"):
                self.assertIn(f"]({target})", readme)
            self.assertIn("Moru-Windows-x64.exe", readme)
