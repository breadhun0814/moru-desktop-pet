"""Pixel poses for the nap bell, based on the existing curled-up Moru."""
from pathlib import Path
import sys

from PySide6.QtCore import Qt
from PySide6.QtGui import QImage, QPainter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from redraw_six import face_patch, fill, poly, step


MOTION = Path("outputs/Moru/moru/assets/motion")
asleep = QImage(str(MOTION / "sleep.png")).copy(0, 0, 96, 96)
sheet = QImage(96 * 6, 96, QImage.Format_ARGB32)
sheet.fill(Qt.transparent)
output = QPainter(sheet)
for index, lift in enumerate((0, 3, 6, 3, 1, 0)):
    pose = asleep.copy()
    if index >= 3:
        face_patch(pose, 34, 52, 72, 79, 70, 79)
    painter = QPainter(pose)
    if lift:
        poly(painter, [(14, 50), (15, 45), (18, 44 - lift), (21, 43 - lift),
                       (25, 46 - lift // 2), (28, 51), (23, 54), (14, 54)], "#352d32")
        poly(painter, [(16, 50), (18, 46), (20, 45 - lift), (23, 45 - lift),
                       (26, 50), (23, 53), (16, 52)], "#b69c99")
        poly(painter, [(17, 51), (19, 47), (21, 46 - lift), (22, 47 - lift),
                       (24, 50), (21, 52)], "#d29b9d")
        fill(painter, 19, 46 - lift, 2, 1, "#edd1c4")
    if index >= 3:
        opening = (1, 4, 2)[index - 3]
        poly(painter, [(34, 74), (36, 72 - opening // 2), (46, 72 - opening // 2),
                       (51, 74), (48, 76 + opening - 2), (39, 76 + opening - 2)], "#332b30")
        step(painter, [(37, 74), (46, 74), (48, 75)], "#f2e3d8", opening // 2 + 1)
        fill(painter, 44, 73, 3, opening + 1, "#524142")
        fill(painter, 46, 73, 1, 1, "#fff0dd")
    painter.end()
    output.drawImage(index * 96, 0, pose)
output.end()
assert sheet.save(str(MOTION / "tower-wake.png"))
