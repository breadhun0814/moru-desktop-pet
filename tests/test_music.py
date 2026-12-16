import unittest
from pathlib import Path

import numpy as np
from PySide6.QtGui import QImage

from moru.music import BASE, NAMES, RHYTHM, settings
from moru.music_audio import Beat, category


class MusicTests(unittest.TestCase):
    def test_settings_and_filter(self):
        self.assertFalse(settings({})["auto"])
        self.assertFalse(settings({"enabled": False, "auto": True})["auto"])
        self.assertEqual(settings({"off":[74, 74, 19, 99]})["off"], [74])
        self.assertEqual(settings({"apps":["edge", "bad"], "bpm":0})["apps"], ["edge"])
        self.assertEqual(category("SpotifyAB.SpotifyMusic"), "spotify")
        self.assertEqual(category("chrome.exe"), "chrome")
        self.assertEqual(category("msedge.exe"), "edge")
        self.assertEqual(category("YouTube Music"), "youtube")

    def test_motion_assets(self):
        self.assertEqual(len(set(RHYTHM)), 19)
        self.assertEqual(len(NAMES), 24)
        for n in range(71,95):
            image = QImage(str(BASE / f"{n}.png"))
            self.assertEqual((image.width(), image.height()), (512,896))
            self.assertEqual(image.format(), QImage.Format_Indexed8)
            self.assertTrue(image.hasAlphaChannel())
            self.assertEqual((BASE / f"{n}-notes.png").exists(), n in RHYTHM)

    def test_pulses_and_silence(self):
        pulse = np.sin(np.arange(960)*.1)
        for bpm in (75,100,120,150):
            beat = Beat()
            for i in range(300):
                beat.feed(pulse*(i % (3000//bpm)==0)*.4, i/50)
            self.assertEqual(beat.result[0], bpm)
            for i in range(100):
                beat.feed(pulse*(i%20==0)*.000001, 6+i/50)
            self.assertEqual(beat.result[0], 0)


    def test_music_lifecycle(self):
        from types import SimpleNamespace
        from unittest.mock import Mock, patch
        from PySide6.QtCore import QObject
        from moru.music import Music
        from moru.music_audio import Track

        class Host(QObject):
            pass

        host = Host()
        host.cfg = {"music": {"auto": True, "off": [71, 72, 82] + [n for n in RHYTHM if n != 77]}}
        host.focus_until = None
        host.pet = Mock()
        host.app = Mock()
        host.random_timer = Mock()
        host.record_pet_activity = Mock()
        host.schedule_random = Mock()
        with patch("moru.music.QTimer"), patch.object(Music, "paint"), patch.object(Music, "busy", return_value=False):
            music = Music(host)
            music.monitor = SimpleNamespace(track=Track("spotify", True, "A"), output=None)
            with patch("moru.music.monotonic", return_value=10) as clock:
                music.tick()
                clock.return_value = 14
                music.tick()
                self.assertFalse(music.active)
                clock.return_value = 15
                music.tick()
                self.assertEqual(music.n, 77)
                music.monitor.track = Track("spotify", True, "B")
                music.tick()
                self.assertEqual(music.n, 80)
                music.monitor.track = Track("spotify", False, "B")
                music.tick()
                self.assertEqual(music.n, 81)
                clock.return_value = 26
                music.tick()
                self.assertFalse(music.active)
                host.schedule_random.assert_called_once()
