from __future__ import annotations

import hashlib
import json
import os
import stat
import tempfile
from pathlib import Path, PurePosixPath
from urllib.request import urlopen
from zipfile import ZipFile

from .library import check

MODEL_NAME = "vosk-model-small-ko-0.22"
MODEL_URL = f"https://alphacephei.com/vosk/models/{MODEL_NAME}.zip"
MODEL_SIZE = 86_914_329
MODEL_SHA256 = "eea36124087fed26c59996a4761519458e3bd185e8ea9d9865ad8760c4a1d989"


def model_ready(path):
    return (path / "am" / "final.mdl").is_file() and (path / "conf" / "model.conf").is_file()


def install_korean_pack(model, cancel, progress):
    if model_ready(model):
        return model
    model.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=model.parent) as temporary:
        stage = Path(temporary)
        archive = stage / "korean.zip"
        received = 0
        percent = 0
        digest = hashlib.sha256()
        progress(0)
        with urlopen(MODEL_URL, timeout=25) as response, archive.open("wb") as output:
            for chunk in iter(lambda: response.read(256 * 1024), b""):
                check(cancel)
                received += len(chunk)
                if received > MODEL_SIZE:
                    raise ValueError("음성 팩의 파일 크기가 안내와 달라요.")
                digest.update(chunk)
                output.write(chunk)
                current = min(99, received * 100 // MODEL_SIZE)
                if current != percent:
                    progress(current)
                    percent = current
        if received != MODEL_SIZE or digest.hexdigest() != MODEL_SHA256:
            raise ValueError("다운로드한 음성 팩을 검증하지 못했어요.")
        with ZipFile(archive) as zipped:
            for member in zipped.infolist():
                check(cancel)
                parts = PurePosixPath(member.filename).parts
                if (not parts or parts[0] != MODEL_NAME or ".." in parts or "\\" in member.filename
                        or ":" in member.filename or stat.S_ISLNK(member.external_attr >> 16)):
                    raise ValueError("음성 팩의 폴더 구조가 올바르지 않아요.")
                zipped.extract(member, stage)
        extracted = stage / MODEL_NAME
        if not model_ready(extracted):
            raise ValueError("한국어 음성 팩에 필요한 파일이 없어요.")
        check(cancel)
        try:
            os.replace(extracted, model)
        except OSError:
            if not model_ready(model):
                raise
        progress(100)
        return model


def microphones():
    import sounddevice

    hosts = sounddevice.query_hostapis()
    return [(index, f'{device["name"]} · {hosts[device["hostapi"]]["name"]}')
            for index, device in enumerate(sounddevice.query_devices()) if device["max_input_channels"]]


def microphone_index(name):
    if not name:
        return None
    for index, label in microphones():
        if label == name:
            return index
    raise ValueError("선택한 마이크를 찾을 수 없어요. 설정에서 다른 마이크를 선택해 주세요.")


class Voice:
    def __init__(self, model, device_name=""):
        import sounddevice
        import vosk

        self.model_path = Path(model)
        if not model_ready(self.model_path):
            raise ValueError("한국어 음성 팩을 설치해 주세요.")
        self.device = sounddevice
        self.device_name = device_name
        self.vosk = vosk
        self.model = None
        self.stream = None
        self.frames = []
        self.frame_count = 0

    def start(self):
        if self.stream:
            return
        index = microphone_index(self.device_name)
        options = self.device.query_devices(index, "input")
        self.rate = round(options["default_samplerate"])
        self.frames = []
        self.frame_count = 0

        def collect(data, frame_count, _time, _status):
            remaining = self.rate * 30 - self.frame_count
            if remaining > 0:
                self.frames.append(bytes(data)[:remaining * 2])
                self.frame_count += min(frame_count, remaining)

        stream = self.device.RawInputStream(samplerate=self.rate, device=index, channels=1,
                                            dtype="int16", callback=collect)
        try:
            stream.start()
        except Exception:
            stream.close()
            raise
        self.stream = stream

    def finish(self):
        if not self.stream:
            return [], 0
        stream, self.stream = self.stream, None
        try:
            stream.stop()
        finally:
            stream.close()
        frames, self.frames = self.frames, []
        return frames, self.rate

    def recognize(self, capture, cancel):
        frames, rate = capture
        check(cancel)
        if not frames:
            return ""
        if self.model is None:
            self.model = self.vosk.Model(str(self.model_path))
        recognizer = self.vosk.KaldiRecognizer(self.model, rate)
        results = []
        for chunk in frames:
            check(cancel)
            if recognizer.AcceptWaveform(chunk):
                results.append(json.loads(recognizer.Result()).get("text", ""))
        results.append(json.loads(recognizer.FinalResult()).get("text", ""))
        return " ".join(part for part in results if part).strip()

