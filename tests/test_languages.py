from pathlib import Path
from string import Formatter
import unittest
from moru import i18n, maltese, music
from moru.dialogue import ACTIONS, parse


class Languages(unittest.TestCase):
    def setUp(self):
        self.addCleanup(i18n.use, i18n.language)

    def test_japanese_font_and_long_vowel(self):
        families = ["Malgun Gothic", "Noto Sans JP", "Meiryo"]
        i18n.use("ja")
        self.assertEqual(i18n.ui_family(families), "Meiryo")
        self.assertEqual(i18n.ui_family(families[:2]), "Noto Sans JP")
        self.assertEqual(i18n.ui_family(["Yu Gothic UI"]), "Yu Gothic UI")
        self.assertIn("タイマー", i18n.tr("집중 타이머"))
        for code in ("en", "zh", "ko"):
            i18n.use(code)
            self.assertEqual(i18n.ui_family(families), "Malgun Gothic")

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

    def test_no_korean_in_translations(self):
        import ast
        for language in ("en", "ja", "zh"):
            i18n.use(language)
            for key in i18n._catalog:
                self.assertNotRegex(i18n.tr(key), "[가-힣]", key)
            for source in (Path(__file__).resolve().parents[1] / "moru").glob("*.py"):
                tree = ast.parse(source.read_text("utf-8-sig"))
                for call in ast.walk(tree):
                    if (isinstance(call, ast.Call) and isinstance(call.func, ast.Name)
                            and call.func.id == "tr" and isinstance(call.args[0], ast.Constant)):
                        self.assertNotRegex(i18n.tr(call.args[0].value), "[가-힣]", str(source))

    def test_alarm_examples_and_dynamic_ui(self):
        from datetime import datetime, timedelta
        from moru.alarms import alarm_timestamp, parse_alarm
        from moru.chatgpt import ChatGPTError
        now = datetime(2026, 12, 29, 14, 30)
        for lang, text in (("en", "Alarm in 10 minutes"), ("ja", "10分後にアラーム"),
                           ("zh", "10分钟后提醒我"), ("ko", "10분 뒤에 알람")):
            i18n.use(lang)
            alarm = parse_alarm(text, now)
            self.assertEqual(alarm.when, now + timedelta(minutes=10))
            self.assertEqual(i18n.alarm_text("생일"), "생일")
            if lang != "ko":
                for value in (i18n.alarm_text(alarm.message), alarm_timestamp(alarm.when),
                              i18n.position("3쪽 · 문단 4"), str(ChatGPTError("로그인 시간이 지났어요. 다시 연결해 주세요."))):
                    self.assertNotRegex(value, "[가-힣]")
            else:
                self.assertIn("오후", alarm_timestamp(alarm.when))

    def test_readme_links(self):
        root = Path(__file__).resolve().parents[1]
        for name in ("README.md", "README.en.md", "README.ja.md", "README.zh-CN.md"):
            readme = (root / name).read_text("utf-8-sig")
            for target in ("README.md", "README.en.md", "README.ja.md", "README.zh-CN.md"):
                self.assertIn(f"]({target})", readme)
            self.assertIn("Moru-Windows-x64.exe", readme)
