import json
from pathlib import Path

from .library import check


class Voice:
    def __init__(self, model):
        import sounddevice
        import vosk

        model = Path(model)
        if not (model / "am").is_dir():
            raise ValueError("한국어 Vosk 모델 폴더가 필요합니다.")
        sounddevice.check_input_settings(channels=1, dtype="int16", samplerate=16000)
        self.device = sounddevice
        self.model_path = model
        self.vosk = vosk
        self.model = None
        self.stream = None
        self.frames = []
        self.frame_count = 0

    def start(self):
        self.frames = []
        self.frame_count = 0

        def collect(data, frame_count, _time, _status):
            if self.frame_count < 16000 * 30:
                self.frames.append(bytes(data))
                self.frame_count += frame_count

        self.stream = self.device.RawInputStream(samplerate=16000, channels=1, dtype="int16", callback=collect)
        self.stream.start()

    def finish(self):
        if self.stream:
            try:
                self.stream.stop()
            finally:
                self.stream.close()
                self.stream = None
        frames, self.frames = self.frames, []
        return frames

    def recognize(self, frames, cancel):
        check(cancel)
        if self.model is None:
            self.model = self.vosk.Model(str(self.model_path))
        recognizer = self.vosk.KaldiRecognizer(self.model, 16000)
        results = []
        for frame in frames:
            check(cancel)
            if recognizer.AcceptWaveform(frame):
                results.append(json.loads(recognizer.Result()).get("text", ""))
        results.append(json.loads(recognizer.FinalResult()).get("text", ""))
        return " ".join(part for part in results if part).strip()

