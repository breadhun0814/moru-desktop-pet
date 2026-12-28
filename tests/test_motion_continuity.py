"""Frame registration and timing checks without a desktop session."""
import unittest

import numpy as np
from PySide6.QtGui import QImage

from moru import maltese
from moru.pet import ACTION_FRAMES


ASSETS = maltese.BASE.parent


def frames(path, width=128, height=112):
    image = QImage(str(path)).convertToFormat(QImage.Format_RGBA8888)
    if image.isNull():
        raise ValueError(path)
    data = np.frombuffer(image.constBits(), np.uint8).copy()
    return data.reshape(-1, height, 4, width, 4).transpose(0, 2, 1, 3, 4).reshape(-1, height, width, 4)


def floor(seq):
    return [np.where(frame[:, :, 3])[0].max() for frame in seq]


class MotionContinuity(unittest.TestCase):
    def test_idle_blink_keeps_silhouette(self):
        poses = [frames(ASSETS / "motion" / name, 96, 96)
                 for name in ("idle.png", "idle-blink.png")]
        np.testing.assert_array_equal(poses[0][:,:,:,3], poses[1][:,:,:,3])
        self.assertFalse(np.array_equal(*poses))

    def test_cat_jump_and_dance(self):
        for number in (3, 26):
            seq = frames(ASSETS / "actions" / f"{number:02}.png")
            self.assertEqual(len(seq), ACTION_FRAMES[number])
            np.testing.assert_array_equal(seq[0], seq[-1])
            np.testing.assert_array_equal(seq[24:,84:], np.repeat(seq[:1,84:], 8, axis=0))

    def test_held_and_release(self):
        for name in maltese.NAMES:
            seq = frames(maltese.directory(name) / "79.png")
            count = len(seq)
            hold = [maltese.lift_index(count, tick, None) for tick in range(420)]
            self.assertEqual(hold[0], 0)
            self.assertLessEqual(max(abs(np.diff(hold[8:]))), 1)
            for tick in (0, 2, 5, 8, 100, 220):
                release = [maltese.lift_index(count, tick, i) for i in range(24)]
                self.assertEqual(release, sorted(release))
                self.assertEqual(release[-1], count - 1)
                self.assertEqual(floor(seq[release[8:]]), floor(seq[:1]) * 16)

    def test_return_to_origin(self):
        for folder in ("actions", *maltese.NAMES):
            for number in (67, 68):
                seq = frames(ASSETS / folder / f"{number}.png")
                self.assertLess(np.any(seq[0] != seq[-1], axis=-1).sum(), 40)

    def test_all_action_frames_have_margins(self):
        for folder in ("actions", *maltese.NAMES):
            for number in range(1, 71):
                with self.subTest(folder=folder, number=number):
                    seq = frames(ASSETS / folder / f"{number:02}.png")
                    expected = (ACTION_FRAMES.get(number, 16) if folder == "actions"
                                else maltese.clips(folder)[number]["count"])
                    self.assertEqual(len(seq), expected)
                    alpha = seq[..., 3]
                    self.assertTrue(alpha.any(axis=(1, 2)).all())
                    self.assertFalse(alpha[:, [0, -1]].any() or alpha[:, :, [0, -1]].any())

    def test_play_pose_contacts_and_margins(self):
        seq = frames(ASSETS / "motion" / "feather.png")
        self.assertEqual(len(seq), 80)
        self.assertFalse(seq[:, :, [0, -1], 3].any() or seq[:, [0, -1], :, 3].any())
        self.assertEqual(len(set(floor(seq[:16]))), 1)
        # The wind-up ends in the compressed take-off pose. At the catch,
        # the lure's local (39, 28) point must fall inside the reaching paw.
        self.assertTrue(seq[32:48, 69, 113, 3].all())
        np.testing.assert_array_equal(seq[0], seq[-1])

    def test_wheel_waits_for_landing(self):
        from types import SimpleNamespace
        from unittest.mock import Mock
        from moru.cat_tower import CatWheel
        wheel = SimpleNamespace(frame=0, update=Mock(), rider=SimpleNamespace(landing_tick=0))
        for tick in range(24):
            wheel.rider.landing_tick = tick
            CatWheel.advance(wheel)
        self.assertEqual(wheel.frame, 0)
        wheel.rider.landing_tick = None
        CatWheel.advance(wheel)
        self.assertEqual(wheel.frame, 1)

    def test_bori_catalog_and_playground(self):
        from PySide6.QtGui import QImageReader
        self.assertEqual(list(maltese.NAMES.values()), ["두부", "설기", "포동이", "보리"])
        root = maltese.directory("fennec")
        clips = maltese.clips("fennec")
        self.assertEqual(set(clips), set(range(84)))
        for n, clip in clips.items():
            size = QImageReader(str(root / f"{n:02}.png")).size().toTuple()
            self.assertEqual(size, (512, 112 * (clip["count"] // 4)))
        for n in maltese.YARD:
            self.assertEqual(QImageReader(str(root / "yard" / f"{n}.png")).size().toTuple(), (128, 112))
        for n in range(71, 95):
            self.assertEqual(QImageReader(str(root / "music" / f"{n}.png")).size().toTuple(), (512, 896))
        self.assertEqual(set(maltese.rests("fennec")), {71, 77})
