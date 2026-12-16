import time
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

from PySide6.QtGui import QImageReader

from moru.dialogue import ACTIONS, parse
from moru.main import Controller
from moru.pet import ACTION_FRAMES


class ActionTests(unittest.TestCase):
    def test_action_sheets_and_names(self):
        directory = Path(__file__).resolve().parents[1] / "moru/assets/actions"
        self.assertGreaterEqual(len(ACTIONS), 70)
        self.assertEqual(len(set(ACTIONS)), len(ACTIONS))
        for number, label in enumerate(ACTIONS, 1):
            with self.subTest(number=number):
                size = QImageReader(str(directory / f"{number:02}.png")).size()
                count = ACTION_FRAMES.get(number, 16)
                self.assertEqual((size.width(), size.height()), (512, 112 * count // 4))
                if 41 <= number <= 70:
                    self.assertEqual(count, 24)
                    self.assertEqual(parse(label).actions, (number,))

    def test_shuffle_cycles(self):
        state = SimpleNamespace(manual_walk=False, can_roam=lambda: True, last_portal_at=time.monotonic(),
                                random_actions=[], last_random_action=None, pet=Mock())
        for _ in range(2):
            previous = state.last_random_action
            cycle = []
            for _ in ACTIONS:
                Controller.choose_roaming_action(state)
                cycle.append(state.last_random_action)
                state.pet.play.assert_called_with((cycle[-1],), autonomous=True)
            self.assertNotEqual(previous, cycle[0])
            self.assertCountEqual(cycle, range(1, len(ACTIONS) + 1))
