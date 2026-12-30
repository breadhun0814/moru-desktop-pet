from pathlib import Path
import sys

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QImage, QPainter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from redraw_six import IDLE, W, H, foreleg, lift_front_paws, spark

BLINK = QImage("work/dot-editor/blink.png")

HEART = (
    ".112.112.",
    "134413441",
    "145444541",
    "144444441",
    ".1444441.",
    "..14441..",
    "...141...",
    "....1....",
)
NODES = [
    (64, 85), (66, 83), (69, 82), (72, 81), (76, 80), (81, 79), (86, 77),
    (92, 74), (98, 70), (103, 65), (107, 59), (109, 52), (108, 45), (108, 37),
    (110, 30), (114, 24),
]
LIFT = [0, 2, 5, 9, 12, 13, 14, 14, 13, 12, 11, 9, 7, 5, 4, 3, 2, 1, 0, 0, 0, 0, 0, 0]


def heart(painter, x, y, size, fade):
    width = len(HEART[0]) * size
    height = len(HEART) * size
    colors = [QColor("#734750"), QColor("#985865"), QColor("#e9adbb"), QColor("#d78d9e"),
              QColor("#f2c1c9")]
    for color in colors:
        color.setAlphaF(fade)
    for row, pixels in enumerate(HEART):
        for col, value in enumerate(pixels):
            if value != ".":
                painter.fillRect(x - width // 2 + col * size, y - height // 2 + row * size,
                                 size, size, colors[int(value) - 1])


def paw(painter, x, y, angle):
    painter.save()
    painter.translate(x, y)
    painter.scale(1, .72)
    foreleg(painter, 0, 0, angle)
    painter.restore()


def render(index):
    frame = QImage(W, H, QImage.Format_ARGB32)
    frame.fill(Qt.transparent)
    painter = QPainter(frame)
    pose = BLINK if 7 <= index <= 10 else IDLE
    lift = LIFT[index]
    if lift:
        pose = lift_front_paws(pose, left=True, right=True)
    painter.drawImage(16, 12 + (1 if index in (2, 3, 17, 18) else 0), pose)
    if lift:
        reach = min(5, max(0, (index - 6) * 1.4))
        y = 91 - round(lift * .65)
        paw(painter, 48 + round(lift * .35), y, -9 - lift * .48)
        paw(painter, 69 + round(reach), y, 9 + lift * .48)
    if 5 <= index < 5 + len(NODES):
        x, y = NODES[index - 5]
        fade = 1 if index <= 16 else (21 - index) / 5
        heart(painter, x, y, 1 if index < 8 or index >= 19 else 2, fade)
        if 12 <= index <= 19:
            spark(painter, min(121, x + 12), y + 4, "#dca9b1", 2)
        if 16 <= index <= 20:
            spark(painter, x - 11, y - 5, "#e9c087", 2)
    painter.end()
    return frame


sheet = QImage(4 * W, 6 * H, QImage.Format_ARGB32)
sheet.fill(Qt.transparent)
painter = QPainter(sheet)
for index in range(24):
    painter.drawImage(index % 4 * W, index // 4 * H, render(index))
painter.end()
assert sheet.save("outputs/Moru/moru/assets/actions/38.png")

