"""Draw the tear wipe on Moru's original face and seated body."""
import sys
from pathlib import Path

from PySide6.QtCore import QRect, Qt
from PySide6.QtGui import QColor, QImage, QPainter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from redraw_six import CLEAN, IDLE, OUTLINE, W, H, fill, lift_front_paws, poly, step, wash_paw


PATH = {
    3: (70, 95), 4: (74, 91), 5: (78, 86), 6: (81, 81), 7: (83, 77),
    8: (84, 75), 9: (84, 77), 10: (84, 80), 11: (81, 86), 12: (74, 93),
}


def eyelids(closed):
    pose = IDLE.copy()
    painter = QPainter(pose)
    for x in (20, 50):
        area = QRect(x, 51, 21, 11)
        painter.drawImage(area, CLEAN, area)
    # Mirror the stepped lids, with the inner corners slightly lower.
    for side in (-1, 1):
        inner = 48 + side * 7
        curve = ((0, 57), (3, 58), (7, 58), (11, 56), (13, 55)) if closed else (
            (0, 55), (3, 56), (8, 56), (13, 54),
        )
        step(painter, [(inner + side * x, y) for x, y in curve], OUTLINE, 2)
        if not closed:
            fill(painter, 26 if side < 0 else 59, 58, 6, 1, "#e7d6ce")
    painter.end()
    return pose


def tear(painter, y, peak=False):
    poly(painter, [(82, y), (85, y + 3), (85, y + 5), (81, y + 5),
                   (80, y + 3)], "#6a9aad")
    fill(painter, 82, y + 2, 2, 3, "#a4d3e1")
    if peak:
        fill(painter, 82, y + 2, 1, 2, "#daedf1")


def tissue(painter, x, y):
    poly(painter, [(x - 11, y - 9), (x - 5, y - 11), (x, y - 8),
                   (x, y - 2), (x - 9, y + 1), (x - 12, y - 3)], "#aa9890")
    poly(painter, [(x - 10, y - 8), (x - 5, y - 10), (x - 1, y - 7),
                   (x - 1, y - 3), (x - 8, y - 1), (x - 11, y - 4)], "#f1e9df")
    step(painter, [(x - 9, y - 5), (x - 6, y - 6), (x - 3, y - 5)], "#d6c7bc", 1)


def render(index, soft, closed):
    frame = QImage(W, H, QImage.Format_ARGB32)
    frame.fill(Qt.transparent)
    painter = QPainter(frame)
    pose = IDLE if index in (0, 15) else closed if 2 <= index <= 12 else soft
    if index in PATH:
        pose = lift_front_paws(pose, right=True)
    painter.drawImage(16, 12, pose)
    if 1 <= index <= 7:
        tear(painter, min(74, 64 + index * 2), peak=index >= 3)
    if index in PATH:
        x, y = PATH[index]
        tissue(painter, x, y)
        painter.save()
        painter.setClipRect(QRect(0, 0, W, 100))
        painter.translate(W, 0)
        painter.scale(-1, 1)
        wash_paw(painter, W - x, y)
        painter.restore()
    painter.end()
    return frame


if __name__ == "__main__":
    soft, closed = eyelids(False), eyelids(True)
    sheet = QImage(4 * W, 4 * H, QImage.Format_ARGB32)
    sheet.fill(Qt.transparent)
    painter = QPainter(sheet)
    for index in range(16):
        painter.drawImage(index % 4 * W, index // 4 * H, render(index, soft, closed))
    painter.end()
    assert sheet.save("outputs/Moru/moru/assets/actions/15.png")
