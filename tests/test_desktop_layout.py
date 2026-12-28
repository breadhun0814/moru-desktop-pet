from pathlib import Path
import unittest

from moru.desktop_layout import DesktopItem, next_organize_move, plan_icon_moves


def icon(key, path, x, y, is_folder=False):
    return DesktopItem(key, Path(path) if path else None, x, y, is_folder)


class DesktopLayoutTests(unittest.TestCase):
    def test_organizes_folders_first_and_sorts_each_group_by_name(self):
        recycle = icon(1, None, 4, 3)
        second_file = icon(2, "y.txt", 84, 63)
        first_folder = icon(3, "b-folder", 84, 33, is_folder=True)
        other_monitor = icon(4, "other-folder", 244, 3, is_folder=True)
        second_folder = icon(5, "Z-folder", 84, 93, is_folder=True)
        first_file = icon(6, "A.txt", 84, 3)
        moves = plan_icon_moves([recycle, second_file, first_folder, other_monitor, second_folder, first_file],
                                (0, 0, 160, 130), (40, 30), True)
        self.assertEqual(moves, [(first_folder, (4, 33)), (second_folder, (4, 63)),
                                 (first_file, (4, 93)), (second_file, (44, 3))])

    def test_prank_never_moves_virtual_icon_or_uses_occupied_cell(self):
        recycle = icon(1, None, 4, 3)
        folder = icon(2, "a-folder", 4, 33, is_folder=True)
        self.assertEqual(plan_icon_moves([recycle, folder], (0, 0, 60, 93), (40, 30), False), [(folder, (4, 63))])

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

    def test_auto_arrange_explains_both_modes_are_blocked(self):
        from unittest.mock import patch
        from moru.desktop_layout import DesktopLayoutError, icon_spacing
        with patch("moru.desktop_layout.com", return_value=0):
            with self.assertRaisesRegex(DesktopLayoutError, "자동 정렬"):
                icon_spacing(None)

    def test_missing_current_spacing_uses_windows_default(self):
        from unittest.mock import patch
        from moru.desktop_layout import icon_spacing

        def shell(view, slot, signature, *args):
            if slot == 14:
                return 1
            if slot == 12:
                return -1
            self.assertEqual(slot, 13)
            args[0]._obj.x, args[0]._obj.y = 80, 100
            return 0

        with patch("moru.desktop_layout.com", side_effect=shell):
            self.assertEqual(icon_spacing(None), (80, 100))

    def test_shell_requests_do_not_reuse_general_workers(self):
        from threading import Event, current_thread
        from moru.main import Jobs
        jobs = Jobs()
        self.addCleanup(jobs.close)
        workers = []
        for key in ("other", "desktop-layout", "desktop-drop"):
            done = Event()

            def run(cancel):
                workers.append(current_thread())
                done.set()

            jobs.start(key, run)
            self.assertTrue(done.wait(3))
        self.assertIsNot(workers[0], workers[1])
        self.assertIs(workers[1], workers[2])
