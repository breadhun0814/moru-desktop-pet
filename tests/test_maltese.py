import unittest
from types import SimpleNamespace

from PySide6.QtGui import QImageReader

from moru import maltese
from moru.dialogue import ACTIONS
from moru.main import Controller


class MalteseTests(unittest.TestCase):
    def test_timeline_and_assets(self):
        self.assertEqual([maltese.CLIPS[i]["title"] for i in range(1, 71)], list(ACTIONS))
        self.assertEqual(set(maltese.CLIPS), set(range(84)))
        for number, clip in maltese.CLIPS.items():
            with self.subTest(clip=number):
                size = QImageReader(str(maltese.BASE / f"{number:02}.png")).size()
                self.assertEqual(size.toTuple(), (512, 112 * (clip["count"] // 4)))
                delta = maltese.duration(number)*64 - clip["count"]*clip["ms"]
                self.assertTrue(0 <= delta < 64)
        for number in range(71, 95):
            path = maltese.BASE / "music" / f"{number}.png"
            self.assertEqual(QImageReader(str(path)).size().toTuple(), (512, 896))

    def test_persist_and_fallback(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as directory:
            state = SimpleNamespace(config_file=Path(directory) / "settings.json")
            self.assertEqual(Controller.load(state)["character"], "moru")
            state.config_file.write_text('{"character":"other","size":4}', encoding="utf8")
            state.cfg = Controller.load(state)
            self.assertEqual(state.cfg["character"], "moru")
            state.cfg["character"] = "maltese"
            Controller.save(state)
            restored = Controller.load(state)
            self.assertEqual((restored["character"], restored["size"]), ("maltese", 4))


    def test_empty_props_and_sleep_cycle(self):
        for number in maltese.YARD:
            path = maltese.BASE / "yard" / f"{number}.png"
            self.assertEqual(QImageReader(str(path)).size().toTuple(), (128, 112))
        for number, (start, end) in maltese.REST.items():
            indices = [maltese.resting_frame(number, i) for i in range(800)]
            self.assertEqual(indices[:start], list(range(start)))
            self.assertEqual(set(indices[start:]), set(range(start, end + 1)))
            self.assertTrue(all(abs(a - b) == 1 for a, b in zip(indices, indices[1:])))
