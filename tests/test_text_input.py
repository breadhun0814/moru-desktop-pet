import json
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest

from moru.main import Controller


class TextInputTests(unittest.TestCase):
    def test_previous_microphone_preferences_are_retired(self):
        old = dict(voice_enabled=True, voice_capture="continuous", voice_device="device",
                   voice_autosend=True, voice_engine="whisper", voice_language="ko", vosk="model")
        kept = dict(speak=True, volume=37, speak_rate=3, speak_style="natural",
                    natural_voice_path="test", music={"enabled": True}, reminders={"key": {}})
        with TemporaryDirectory() as tmp:
            p = Path(tmp) / "settings.json"
            p.write_text(json.dumps({**old, **kept}), encoding="utf-8")
            controller = SimpleNamespace(config_file=p)
            controller.cfg = Controller.load(controller)
            Controller.save(controller)
            saved = json.loads(p.read_text(encoding="utf-8"))
            self.assertFalse(old.keys() & saved.keys())
            self.assertEqual({k: saved[k] for k in kept}, kept)
