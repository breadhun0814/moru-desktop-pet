"""Playback of the Dubu, Seolgi, Podongi and Bori timelines on the shared Pet clock."""
import json
from functools import lru_cache
from math import pi, sin
from pathlib import Path

from PySide6.QtCore import QRect
from PySide6.QtGui import QPainter, QPixmap

from .i18n import tr
from .cat_tower import CatFurniture

BASE = Path(__file__).parent / "assets" / "maltese"
CLIPS = {item["id"]: item for item in json.loads((BASE / "index.json").read_text(encoding="utf8"))}
DISPLAY_NAME = "두부"
YARD = range(71, 79)
STAGES = {"attention": 37, "search": 80, "choice": 19, "copy": 82, "copied": 81,
          "answer": 39, "path": 36, "empty": 18}
TARGET = QRect(0, 4, 44, 39)


# Stable breathing intervals, after settling and before the wake-up frames.
REST = {71: (20, 39), 72: (20, 49), 77: (42, 56)}


NAMES = {"maltese": DISPLAY_NAME, "penguin": "설기", "seal": "포동이", "fennec": "보리"}
YARD_KEYS = {"maltese": "dog", "penguin": "penguin", "seal": "seal", "fennec": "fennec"}
PENGUIN_REST = {71: (14, 42), 77: (17, 47)}
FENNEC_REST = {71: (14, 47), 77: (20, 44)}
SEAL_REST = {71: (14, 47), 77: (16, 48)}


@lru_cache(maxsize=len(NAMES))
def clips(character):
    if character == "maltese":
        return CLIPS
    path = directory(character) / "index.json"
    return {item["id"]: item for item in json.loads(path.read_text(encoding="utf8"))}


def rests(character):
    if character == "fennec":
        return FENNEC_REST
    if character == "seal":
        return SEAL_REST
    return PENGUIN_REST if character == "penguin" else REST


def directory(character):
    if character not in NAMES:
        raise ValueError(character)
    return BASE.parent / character


class DogFurniture(CatFurniture):
    WIDTH, HEIGHT, SEAT_Y = 44, 43, 40

    def __init__(self, number, scale, top):
        self.number = number
        self.character = "maltese"
        self.TITLE = CLIPS[number]["title"]
        super().__init__(scale, top)
        self.set_character("maltese")

    def set_character(self, character):
        self.character = character
        self.TITLE = tr(clips(character)[self.number]["title"])
        self.setWindowTitle(self.TITLE)
        prefix = YARD_KEYS[character]
        self.key = f"{prefix}_yard_{self.number}_position"
        self.art = self.make_art()
        self.setToolTip(self.TITLE + " · " + tr("드래그해서 이동하고 {pet}를 올려놓으세요").format(pet=tr(NAMES[character])))

    def make_art(self):
        return QPixmap(str(directory(self.character) / "yard" / f"{self.number}.png"))

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.scale(self.scale, self.scale)
        painter.drawPixmap(TARGET, self.art)
        painter.end()

    def accepts(self, point, feet):
        # Floor props can be targeted with the pup's feet or the pointer.
        zone = self.geometry()
        if self.character == "maltese" and self.number in (74, 75, 77, 78):
            zone.adjust(0, 16 * self.scale, 0, 0)
        return zone.contains(point) or zone.adjusted(0, 0, 0, 4 * self.scale).contains(feet)


def resting_frame(number, index, character="maltese"):
    start, end = rests(character)[number]
    if index < end:
        return index
    period = 2 * (end - start)
    return start + abs((index - start + period // 2) % period - period // 2)


@lru_cache(maxsize=3)
def sheet(number, character="maltese"):
    name = "walk" if number == -1 else f"{number:02}"
    image = QPixmap(str(directory(character) / (name + ".png")))
    count = 32 if number == -1 else clips(character)[number]["count"]
    if image.width() != 512 or image.height() != 112 * (count // 4):
        raise RuntimeError(f"{NAMES[character]} 동작을 불러올 수 없습니다. {name}")
    return image


def duration(number, character="maltese"):
    clip = clips(character)[number]
    return (clip["count"] * clip["ms"] + 63) // 64


def paint_cell(painter, number, index, mirror=False, character="maltese"):
    if mirror:
        painter.translate(44, 0)
        painter.scale(-1, 1)
    source = QRect(index % 4 * 128, index // 4 * 112, 128, 112)
    painter.drawPixmap(TARGET, sheet(number, character), source)


def walk(pet, painter):
    if pet.roam_phase == "climb":
        progress = min(1.0, pet.roam_time / pet.roam_duration)
        tilt = min(1.0, min(progress, 1 - progress) * 6)
        turn = tilt * tilt * (3 - 2 * tilt)
        # Clear the long tail during the turn, then place the feet by the wall.
        offset = {"maltese": 4.8, "penguin": 3.8, "seal": 2.8, "fennec": 3.0}[pet.character]
        # Bori's large trailing ear sweeps below the window halfway through a turn.
        rise = 3 * sin(pi * turn) + .7 * turn if pet.character == "fennec" else 0
        painter.translate(22 + pet.direction * offset * turn ** 4, 22 - rise)
        painter.rotate(-pet.direction * 80 * turn)
        painter.translate(-22, -22)
        phase = sin(pi * progress) * pet.roam_duration / pi
        frame = int(phase * 31.25)
    else:
        frame = (pet.frame * 4 + pet.subframe) // 2
    paint_cell(painter, -1, frame % 32, pet.direction > 0, pet.character)


def lift_index(count, ticks, landing):
    """Follow clip 79's lift, suspended pose, contact and recovery keyframes."""
    last = count - 1
    if landing is None:
        if ticks < 8:
            return round(last * .14 * ticks / 8)
        # Reverse the held loop at both ends to avoid a jump in head angle.
        span = round(last * .61) - round(last * .14)
        phase = (ticks - 8) // 3 % (2 * span)
        return round(last * .14) + min(phase, 2 * span - phase)
    contact = 3 * count // 4
    if landing < 8:
        # A quick release starts at the current height, never at full lift.
        height = min(ticks, 8) / 8
        return round(contact - (contact - .61 * last) * height * (1 - landing / 8))
    return contact + round((last - contact) * min(15, landing - 8) / 15)


def draw(pet, painter):
    character = pet.character
    elapsed = pet.frame * 64 + pet.subframe * 16
    if pet.dragged or pet.landing_tick is not None:
        index = lift_index(clips(character)[79]["count"], pet.drag_ticks, pet.landing_tick)
        # Release any residual rotation before the paws reach the floor.
        sway = pet.drag_sway if pet.dragged else pet.landing_sway * max(0, 1 - pet.landing_tick / 8)
        painter.translate(22, 10)
        painter.rotate(sway)
        painter.translate(-22, -10)
        paint_cell(painter, 79, index, character=character)
        return
    if pet.portal_motion:
        pet.draw_portal_motion(painter)
        return
    if pet.roam_phase or pet.icon_moving or pet.toy_moving:
        walk(pet, painter)
        return
    if pet.stage != "idle":
        number = STAGES.get(pet.stage, 0)
        elapsed = pet.stage_frame * 64 + pet.subframe * 16
    elif pet.action:
        number = pet.action
    elif pet.music_frame:
        painter.drawPixmap(TARGET, *pet.music_frame)
        return
    else:
        number = pet.yard
    clip = clips(character)[number]
    index = elapsed // clip["ms"]
    if pet.action and pet.stage == "idle":
        index = min(clip["count"] - 1, index)
    elif number in rests(character):
        index = min(index, clip["count"] - 1) if pet.waking else resting_frame(number, index, character)
    else:
        index %= clip["count"]
    paint_cell(painter, number, index, number in (1, 2) and pet.direction > 0, character)

