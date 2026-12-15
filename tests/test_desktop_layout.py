from pathlib import Path
import unittest

from moru.desktop_layout import DesktopItem, next_organize_move, plan_icon_moves


def icon(key, path, x, y):
    return DesktopItem(key, Path(path) if path else None, x, y)


class DesktopLayoutTests(unittest.TestCase):
    def test_organizes_files_by_name_around_untouched_icons(self):
        recycle = icon(1, None, 4, 3)
        second = icon(2, "B.txt", 84, 63)
        first = icon(3, "a.txt", 84, 33)
        other_monitor = icon(4, "other.txt", 244, 3)
        moves = plan_icon_moves([recycle, second, first, other_monitor], (0, 0, 160, 130), (40, 30), True)
        self.assertEqual(moves, [(first, (4, 33)), (second, (4, 63))])

    def test_prank_never_moves_virtual_icon_or_uses_occupied_cell(self):
        recycle = icon(1, None, 4, 3)
        file = icon(2, "a.txt", 4, 33)
        self.assertEqual(plan_icon_moves([recycle, file], (0, 0, 60, 93), (40, 30), False), [(file, (4, 63))])

    def test_no_plan_when_no_file_or_free_space(self):
        fixed = icon(1, None, 4, 3)
        file = icon(2, "a.txt", 4, 33)
        self.assertEqual(plan_icon_moves([fixed], (0, 0, 45, 64), (40, 30), True), [])
        self.assertEqual(plan_icon_moves([fixed, file], (0, 0, 45, 64), (40, 30), False), [])

    def test_empty_monitor_does_not_pick_files_from_another_monitor(self):
        other_monitor = icon(1, "file.txt", 4, 3)
        empty_monitor_bounds = (160, 0, 320, 130)
        self.assertEqual(plan_icon_moves([other_monitor], empty_monitor_bounds, (40, 30), False), [])
        self.assertIsNone(next_organize_move([other_monitor], empty_monitor_bounds, (40, 30)))

    def test_organization_breaks_a_swap_using_an_empty_slot(self):
        first = icon(1, "a.txt", 4, 33)
        second = icon(2, "b.txt", 4, 3)
        items = [first, second]
        for expected in ((1, (4, 63)), (2, (4, 33)), (1, (4, 3))):
            source, destination = next_organize_move(items, (0, 0, 60, 93), (40, 30))
            self.assertEqual((source.pidl, destination), expected)
            items = [icon(item.pidl, item.path, *destination) if item == source else item for item in items]
        self.assertIsNone(next_organize_move(items, (0, 0, 60, 93), (40, 30)))
