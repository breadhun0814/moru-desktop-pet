from __future__ import annotations

import hashlib
import os
import re
import tempfile
from functools import lru_cache
from pathlib import Path
from threading import Lock
from urllib.request import urlopen

from PySide6.QtCore import QObject
from PySide6.QtTextToSpeech import QTextToSpeech

from .library import check


PACK_NAME = "supertonic-3-ko"
MODEL_URL = "https://huggingface.co/Supertone/supertonic-3"
REVISION = "3cadd1ee6394adea1bd021217a0e650ede09a323"
FILES = {
    "LICENSE": (15007, "0d944a9110fed9a9602d60e0423a272903e7bd21ab060490774efc77c2275e9f"),
    "onnx/duration_predictor.onnx": (3700147, "c3eb91414d5ff8a7a239b7fe9e34e7e2bf8a8140d8375ffb14718b1c639325db"),
    "onnx/text_encoder.onnx": (36416150, "c7befd5ea8c3119769e8a6c1486c4edc6a3bc8365c67621c881bbb774b9902ff"),
    "onnx/tts.json": (8253, "42078d3aef1cd43ab43021f3c54f47d2d75ceb4e75f627f118890128b06a0d09"),
    "onnx/unicode_indexer.json": (277676, "9bf7346e43883a81f8645c81224f786d43c5b57f3641f6e7671a7d6c493cb24f"),
    "onnx/vector_estimator.onnx": (256534781, "883ac868ea0275ef0e991524dc64f16b3c0376efd7c320af6b53f5b780d7c61c"),
    "onnx/vocoder.onnx": (101424195, "085de76dd8e8d5836d6ca66826601f615939218f90e519f70ee8a36ed2a4c4ba"),
    "voice_styles/F1.json": (292046, "bbdec6ee00231c2c742ad05483df5334cab3b52fda3ba38e6a07059c4563dbc2"),
}
PACK_SIZE = sum(size for size, _ in FILES.values())
_synthesis_lock = Lock()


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



def spoken_text(text):
    """Keep the words and pauses of a chat reply without its display markup."""
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"(?ms)^[ \t]*(?:```|~~~)[^\n]*\n.*?(?:^[ \t]*(?:```|~~~)[ \t]*$|\Z)", "", text)
    text = re.sub(r"!?\[([^\[\]\n]+)\]\((?:https?://|mailto:)[^\s)]+\)", r"\1", text)
    text = re.sub(r"(?<!\w)(\*\*|__|\*|_|\~\~)(?=\S)([^\n]+?)(?<=\S)\1(?!\w)", r"\2", text)
    text = re.sub(r"`([^`\n]+)`", r"\1", text)
    paragraphs = []
    lines = []
    for line in text.splitlines():
        line = line.strip()
        if re.fullmatch(r"([-*_])(?:[ \t]*\1){2,}", line):
            line = ""
        marker = re.match(r"^(?:#{1,6}|>|[-+*]|\d+[.)])\s+", line)
        if (not line or marker) and lines:
            paragraphs.append(" ".join(lines))
            lines.clear()
        if marker:
            line = line[marker.end():]
            if re.search(r"[.!?。？！…]$", line) is None:
                line += "."
            paragraphs.append(line)
        elif line:
            lines.append(line)
    if lines:
        paragraphs.append(" ".join(lines))
    return "\n\n".join(paragraphs)


def pack_ready(model):
    try:
        return all((model / name).stat().st_size == size for name, (size, _) in FILES.items())
    except OSError:
        return False


def install_pack(model, cancel, progress):
    if pack_ready(model):
        return model
    model.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=model.parent) as temporary:
        stage = Path(temporary) / PACK_NAME
        completed = 0
        for name, (size, digest) in FILES.items():
            path = stage / name
            path.parent.mkdir(parents=True, exist_ok=True)
            download_verified(f"{MODEL_URL}/resolve/{REVISION}/{name}", path, size, digest, cancel,
                              lambda fraction: progress((completed * 100 + size * fraction) // PACK_SIZE))
            completed += size
        check(cancel)
        try:
            os.replace(stage, model)
        except OSError:
            if not pack_ready(model):
                raise
    progress(100)
    return model


@lru_cache(maxsize=1)
def load_model(model):
    from supertonic import TTS

    tts = TTS(model="supertonic-3", model_dir=model, auto_download=False,
              intra_op_num_threads=min(4, max(1, (os.cpu_count() or 2) // 2)), inter_op_num_threads=1)
    return tts, tts.get_voice_style("F1")


def synthesize(model, text, speed, cancel):
    with _synthesis_lock:
        check(cancel)
        tts, style = load_model(model)
        check(cancel)
        audio, _ = tts.synthesize(text, voice_style=style, lang="ko", speed=speed,
                                  total_steps=8, silence_duration=0.30)
        check(cancel)
        return audio.flatten().astype("float32", copy=False), tts.sample_rate


def speak(model, text, speed, volume, cancel):
    from sounddevice import OutputStream

    audio, rate = synthesize(model, text, speed, cancel)
    audio *= volume
    try:
        with OutputStream(samplerate=rate, channels=1, dtype="float32") as stream:
            block = rate // 25
            for start in range(0, len(audio), block):
                check(cancel)
                stream.write(audio[start:start + block].reshape(-1, 1))
    except Exception:
        check(cancel)
        raise


class NaturalSpeech(QObject):
    name = "자연스러운 한국어 · Supertonic"

    def __init__(self, parent, jobs, model, volume, rate):
        super().__init__(parent)
        self.jobs = jobs
        self.model = model
        self.volume = volume / 100
        self.speed = max(.75, min(1.3, .98 + rate / 150))

    def say(self, text):
        text = spoken_text(text)
        if text:
            self.jobs.start("speech-play", lambda cancel: speak(self.model, text, self.speed, self.volume, cancel))

    def stop(self):
        self.jobs.cancel("speech-play")

    def state(self):
        return QTextToSpeech.State.Speaking if "speech-play" in self.jobs.active else QTextToSpeech.State.Ready
