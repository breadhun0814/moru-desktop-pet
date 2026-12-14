from __future__ import annotations

import hashlib
import json
import os
import stat
import subprocess
import sys
import tempfile
import time
import wave
from collections import deque
from pathlib import Path, PurePosixPath
from urllib.request import urlopen
from zipfile import ZipFile

from .library import check

MODEL_NAME = "vosk-model-small-ko-0.22"
MODEL_URL = f"https://alphacephei.com/vosk/models/{MODEL_NAME}.zip"
MODEL_SIZE = 86_914_329
MODEL_SHA256 = "eea36124087fed26c59996a4761519458e3bd185e8ea9d9865ad8760c4a1d989"
WHISPER_PACK_NAME = "whisper-small-ko-b5907"
WHISPER_MODEL = "ggml-small-q5_1.bin"
WHISPER_MODEL_SIZE = 190_085_487
WHISPER_MODEL_SHA256 = "ae85e4a935d7a567bd102fe55afc16bb595bdb618e11b2fc7591bc08120411bb"
WHISPER_MODEL_URL = f"https://huggingface.co/ggerganov/whisper.cpp/resolve/5359861c739e955e79d9a303bcbc70fb988958b1/{WHISPER_MODEL}"
WHISPER_ENGINE_URL = "https://github.com/ggml-org/whisper.cpp/releases/download/b5907/whisper-bin-x64.zip"
WHISPER_ENGINE_SIZE = 9_168_428
WHISPER_ENGINE_SHA256 = "ecca07b277d943e9b9f4712856a144b857271a6b333104e511e1988e80db582b"
WHISPER_ENGINE_FILES = frozenset({
    "whisper-cli.exe", "whisper.dll", "ggml.dll", "ggml-base.dll", "ggml-cpu-x64.dll",
    "ggml-cpu-sse42.dll", "ggml-cpu-sandybridge.dll", "ggml-cpu-haswell.dll",
    "ggml-cpu-icelake.dll", "ggml-cpu-skylakex.dll", "ggml-cpu-cascadelake.dll",
    "ggml-cpu-alderlake.dll", "ggml-cpu-cannonlake.dll",
})


def model_ready(path):
    return (path / "am" / "final.mdl").is_file() and (path / "conf" / "model.conf").is_file()


def whisper_ready(path):
    try:
        return (path / WHISPER_MODEL).stat().st_size == WHISPER_MODEL_SIZE and all(
            (path / name).is_file() for name in WHISPER_ENGINE_FILES
        )
    except OSError:
        return False


def download_verified(url, path, size, sha256, cancel, progress):
    received = 0
    percent = -1
    digest = hashlib.sha256()
    with urlopen(url, timeout=25) as response, path.open("wb") as output:
        for chunk in iter(lambda: response.read(256 * 1024), b""):
            check(cancel)
            received += len(chunk)
            if received > size:
                raise ValueError("음성 팩의 파일 크기가 안내와 달라요.")
            digest.update(chunk)
            output.write(chunk)
            current = min(99, received * 100 // size)
            if current != percent:
                progress(current)
                percent = current
    if received != size or digest.hexdigest() != sha256:
        raise ValueError("다운로드한 음성 팩을 검증하지 못했어요.")


def install_korean_pack(model, cancel, progress):
    if model_ready(model):
        return model
    model.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=model.parent) as temporary:
        stage = Path(temporary)
        archive = stage / "korean.zip"
        progress(0)
        download_verified(MODEL_URL, archive, MODEL_SIZE, MODEL_SHA256, cancel, progress)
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


def install_whisper_pack(model, cancel, progress):
    if whisper_ready(model):
        return model
    model.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=model.parent) as temporary:
        stage = Path(temporary)
        archive = stage / "engine.zip"
        extracted = stage / "voice-pack"
        extracted.mkdir()
        progress(0)
        download_verified(WHISPER_ENGINE_URL, archive, WHISPER_ENGINE_SIZE, WHISPER_ENGINE_SHA256, cancel,
                          lambda percent: progress(percent // 20))
        with ZipFile(archive) as zipped:
            for name in sorted(WHISPER_ENGINE_FILES):
                check(cancel)
                member = zipped.getinfo(f"Release/{name}")
                if stat.S_ISLNK(member.external_attr >> 16):
                    raise ValueError("음성 팩의 폴더 구조가 올바르지 않아요.")
                with zipped.open(member) as source, (extracted / name).open("wb") as output:
                    for block in iter(lambda: source.read(256 * 1024), b""):
                        check(cancel)
                        output.write(block)
        archive.unlink()
        download_verified(f"{WHISPER_MODEL_URL}?download=true", extracted / WHISPER_MODEL,
                          WHISPER_MODEL_SIZE, WHISPER_MODEL_SHA256, cancel,
                          lambda percent: progress(5 + percent * 94 // 100))
        check(cancel)
        try:
            os.replace(extracted, model)
        except OSError:
            if not whisper_ready(model):
                raise
        progress(100)
        return model


def whisper_recognize(model, capture, language, cancel):
    import audioop

    check(cancel)
    frames, rate = capture
    pcm = b"".join(frames)
    if rate <= 0 or len(pcm) < rate // 2:
        return ""
    samples = audioop.ratecv(pcm, 2, 1, rate, 16000, None, 1, 1)[0] if rate != 16000 else pcm
    peak = audioop.max(samples, 2)
    if peak < 65 or audioop.rms(samples, 2) < 10:
        return ""
    if peak < 6000:
        samples = audioop.mul(samples, 2, min(3, 6000 / peak))
    language = language if language in {"ko", "auto", "en"} else "ko"
    threads = str(max(1, min(4, (os.cpu_count() or 2) // 2)))
    with tempfile.TemporaryDirectory(dir=model, prefix="recording-") as temporary:
        recording = Path(temporary)
        with wave.open(str(recording / "speech.wav"), "wb") as stream:
            stream.setparams((1, 2, 16000, 0, "NONE", "not compressed"))
            stream.writeframes(samples)
        env = os.environ.copy()
        if getattr(sys, "frozen", False):
            bundle = Path(sys._MEIPASS)
            env["PATH"] = os.pathsep.join((str(bundle), str(bundle / "PySide6"), env.get("PATH", "")))
        args = [
            str(model / "whisper-cli.exe"), "-ng", "-l", language, "-nt", "-np", "-sns",
            "-otxt", "-of", "transcript", "-m", f"../{WHISPER_MODEL}", "-f", "speech.wav", "-t", threads,
        ]
        check(cancel)
        try:
            process = subprocess.Popen(args, cwd=recording, env=env, stdin=subprocess.DEVNULL,
                                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                       creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        except OSError as exc:
            raise RuntimeError("정확한 인식 팩을 실행할 수 없어요. 음성 설정에서 가벼운 인식을 선택해 보세요.") from exc
        try:
            deadline = time.monotonic() + 120
            while process.poll() is None:
                check(cancel)
                if time.monotonic() >= deadline:
                    raise RuntimeError("정확한 인식에 시간이 너무 오래 걸려요. 짧게 나눠 말해 주세요.")
                cancel.wait(0.12)
        finally:
            if process.poll() is None:
                process.kill()
                process.wait()
        check(cancel)
        if process.returncode:
            raise RuntimeError("정확한 인식을 완료하지 못했어요. 음성 설정에서 가벼운 인식도 사용할 수 있어요.")
        transcript = recording / "transcript.txt"
        return " ".join(transcript.read_text(encoding="utf-8-sig").split()) if transcript.is_file() else ""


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


class Utterance:
    """Keep a short lead-in and end a turn after a pause in speech."""

    def __init__(self, rate):
        from audioop import rms

        self.rms = rms
        self.rate = rate
        self.lead_in = deque()
        self.lead_count = 0
        self.frames = []
        self.frame_count = 0
        self.loud_frames = 0
        self.quiet_frames = 0
        self.background = 32.0
        self.ready = False

    def add(self, block):
        if not block or self.ready:
            return
        count = len(block) // 2
        level = self.rms(block, 2)
        loud = level >= max(90, self.background * 2.8)
        if not self.frames:
            self.lead_in.append(block)
            self.lead_count += count
            lead_limit = self.rate // 3
            while self.lead_count - len(self.lead_in[0]) // 2 >= lead_limit:
                self.lead_count -= len(self.lead_in.popleft()) // 2
            if loud:
                self.loud_frames += count
            else:
                self.loud_frames = 0
                self.background = self.background * 0.93 + level * 0.07
            if self.loud_frames >= self.rate * .14:
                self.frames = list(self.lead_in)
                self.frame_count = self.lead_count
                self.lead_in.clear()
            return

        remaining = self.rate * 30 - self.frame_count
        kept = min(remaining, count)
        self.frames.append(block[:kept * 2])
        self.frame_count += kept
        self.quiet_frames = 0 if loud else self.quiet_frames + kept
        self.ready = self.quiet_frames >= self.rate * .85 or self.frame_count >= self.rate * 30


class Voice:
    def __init__(self, model, device_name="", *, engine="vosk", language="ko"):
        import sounddevice

        self.model_path = Path(model)
        self.engine = engine
        self.language = language
        ready = whisper_ready if engine == "whisper" else model_ready
        if not ready(self.model_path):
            raise ValueError("한국어 음성 팩을 설치해 주세요.")
        self.device = sounddevice
        self.device_name = device_name
        self.model = None
        self.stream = None
        self.frames = []
        self.frame_count = 0
        self.utterance = None

    @property
    def utterance_ready(self):
        return self.utterance is not None and self.utterance.ready

    def start(self, *, continuous=False):
        if self.stream:
            return
        index = microphone_index(self.device_name)
        options = self.device.query_devices(index, "input")
        self.rate = round(options["default_samplerate"])
        self.frames = []
        self.frame_count = 0
        self.utterance = Utterance(self.rate) if continuous else None
        utterance = self.utterance

        def collect(data, frame_count, _time, _status):
            if utterance is not None:
                utterance.add(bytes(data))
                return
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
        utterance, self.utterance = self.utterance, None
        frames, self.frames = self.frames, []
        if utterance is not None:
            frames = utterance.frames
        return frames, self.rate

    def recognize(self, capture, cancel):
        if self.engine == "whisper":
            return whisper_recognize(self.model_path, capture, self.language, cancel)
        import vosk

        frames, rate = capture
        check(cancel)
        if not frames:
            return ""
        if self.model is None:
            self.model = vosk.Model(str(self.model_path))
        recognizer = vosk.KaldiRecognizer(self.model, rate)
        results = []
        for chunk in frames:
            check(cancel)
            if recognizer.AcceptWaveform(chunk):
                results.append(json.loads(recognizer.Result()).get("text", ""))
        results.append(json.loads(recognizer.FinalResult()).get("text", ""))
        return " ".join(part for part in results if part).strip()

