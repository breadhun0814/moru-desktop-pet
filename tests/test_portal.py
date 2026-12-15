import random
import unittest

from PySide6.QtCore import QPoint, QRect

from moru.portal import gate_bounds, plan_portal


class PortalTests(unittest.TestCase):
    def test_exit_has_room_and_stays_on_the_same_monitor(self):
        area = QRect(-1500, 80, 1440, 900)
        pet = QRect(-300, 785, 132, 129)
        furniture = QRect(-480, 160, 220, 220)
        path = plan_portal(area, pet, 3, 1, [furniture], random.Random(17))
        self.assertIsNotNone(path)
        landing = QRect(path.exit + QPoint((5 if path.direction > 0 else -49) * 3, -120), pet.size())
        exit_area = gate_bounds(path.exit, 3).united(landing)
        self.assertTrue(area.contains(exit_area))
        self.assertFalse(exit_area.intersects(furniture))
        self.assertFalse(exit_area.intersects(gate_bounds(path.entrance, 3)))

    def test_screen_edge_uses_the_other_direction_and_keeps_the_ring_visible(self):
        area = QRect(0, 0, 1200, 700)
        pet = QRect(1068, 571, 132, 129)
        path = plan_portal(area, pet, 3, 1, [], random.Random(27))
        self.assertEqual(path.direction, -1)
        self.assertTrue(area.contains(gate_bounds(path.entrance, 3)))

    def test_no_portal_when_there_is_no_open_space(self):
        area = QRect(0, 0, 1200, 700)
        pet = QRect(300, 250, 132, 129)
        self.assertIsNone(plan_portal(area, pet, 3, 1, [area], random.Random(15)))
