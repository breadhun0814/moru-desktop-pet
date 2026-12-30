"""Rasterize the side and back poses for the turn and tail chase."""
from pathlib import Path
import sys
from PySide6.QtCore import Qt
from PySide6.QtGui import QImage, QPainter
sys.path.insert(0, str(Path(__file__).resolve().parent))
from make_motions import W, H, fill, poly, step

ROOT = Path("outputs/Moru")
ART = ROOT / "moru/assets/actions"
IDLE = QImage(str(ROOT / "art-source/moru-a-face-base.png"))
INK, FUR, DARK = "#33292b", "#a89a96", "#786969"
SHADE, LIGHT, CREAM, EAR = "#8b7979", "#c6b6af", "#f3e8df", "#ce9ca0"


def front(p, shift=0):
    p.drawImage(16, 12 + shift, IDLE)


def line(p, points, outer=7, inner=3, color=SHADE):
    step(p, points, INK, outer)
    inset = (outer - inner) // 2
    step(p, [(x + inset, y + inset) for x, y in points], color, inner)


def back(p, curl=0):
    line(p, [(78, 92), (88, 91), (97, 84 - curl), (102, 73 - curl), (100, 65 - curl),
             (95, 64 - curl), (91, 70 - curl)], 10, 6, DARK)
    poly(p, [(26, 80), (26, 67), (30, 56), (37, 49), (38, 37), (42, 30), (46, 30), (53, 35),
             (57, 42), (67, 42), (73, 36), (80, 31), (86, 31), (89, 38), (89, 48),
             (96, 57), (101, 68), (102, 86), (98, 94), (90, 100), (79, 102),
             (46, 102), (36, 98), (29, 90)], INK)
    poly(p, [(29, 80), (29, 68), (33, 57), (40, 50), (41, 38), (44, 33), (47, 34), (52, 38),
             (56, 45), (69, 45), (76, 37), (82, 34), (86, 35), (87, 49), (93, 58),
             (98, 69), (99, 85), (95, 92), (89, 97), (79, 99), (46, 99), (38, 95), (32, 88)], SHADE)
    poly(p, [(35, 65), (41, 54), (53, 48), (68, 48), (81, 52), (90, 61), (94, 73), (94, 85),
             (87, 93), (77, 96), (50, 96), (39, 91), (34, 82)], FUR)
    step(p, [(36, 65), (42, 56), (51, 51), (60, 50)], LIGHT, 2)
    step(p, [(49, 41), (51, 46), (48, 49)], DARK, 2)
    step(p, [(81, 38), (77, 44), (80, 48)], DARK, 2)
    step(p, [(56, 49), (59, 54), (62, 55)], SHADE, 2)
    step(p, [(65, 49), (66, 55), (65, 58)], SHADE, 2)
    step(p, [(75, 51), (72, 56), (71, 59)], SHADE, 2)
    step(p, [(40, 93), (50, 96), (63, 96)], DARK, 1)


def profile(p, *, lean=0, chase=False, catch=False, tuck=False):
    # Tail is drawn from the rump in one continuous shape and wraps in front of the body.
    if not chase:
        line(p, [(77, 93), (91, 92), (102, 86), (103, 76), (99, 72)], 9, 5)
    poly(p, [(19, 74), (26, 69), (28, 57), (34, 49), (36, 37), (41, 30), (45, 30),
             (53, 36), (56, 43), (62, 44), (70, 38), (76, 37), (81, 42), (81, 51),
             (92, 59), (98, 68), (101, 81), (98, 92), (92, 98), (78, 102), (49, 102),
             (38, 100), (27, 94), (22, 86)], INK)
    poly(p, [(22, 75), (28, 71), (31, 59), (37, 50), (39, 38), (42, 33), (45, 34),
             (51, 39), (54, 46), (63, 47), (72, 40), (76, 40), (78, 44), (78, 52),
             (89, 61), (95, 70), (98, 81), (95, 90), (90, 95), (77, 99), (49, 99),
             (39, 97), (29, 92), (25, 85)], SHADE)
    poly(p, [(24, 77), (30, 72), (33, 59), (39, 52), (51, 49), (62, 48), (75, 52),
             (88, 61), (94, 71), (94, 83), (88, 91), (75, 95), (49, 95),
             (37, 91), (29, 86)], FUR)
    poly(p, [(42, 37), (45, 37), (49, 41), (51, 47), (40, 49)], "#b88f93")
    step(p, [(34, 60), (39, 55), (48, 52), (55, 52)], LIGHT, 2)
    step(p, [(60, 53), (64, 55), (67, 58)], SHADE, 2)
    step(p, [(69, 54), (73, 57), (76, 60)], SHADE, 2)
    if chase:
        poly(p, [(30, 67), (34, 64), (40, 64), (44, 67), (42, 72), (39, 74), (34, 74), (31, 71)], INK)
        poly(p, [(32, 67), (36, 66), (40, 66), (41, 68), (39, 72), (34, 72)], CREAM)
        fill(p, 32, 67, 3, 4, INK)
    else:
        step(p, [(32, 67), (35, 69), (40, 69), (43, 67)], INK, 2)
    fill(p, 21, 75, 4, 2, EAR)
    step(p, [(24, 80), (27, 81), (31, 80)], INK, 1)
    step(p, [(30, 77), (35, 76)], CREAM, 1)
    step(p, [(31, 80), (35, 81)], CREAM, 1)
    if chase:
        tip_y = 76 if catch else 80 - lean
        tail = [(87, 89), (85, 93), (74, 98), (58, 100), (41, 99), (29, 96),
                (20 - lean // 2, 92), (17 - lean // 2, 85), (17 - lean, tip_y + 2), (20 - lean, tip_y)]
        line(p, tail, 9, 5, "#a08e8b")
        step(p, [(23 - lean // 2, 94), (32, 98), (44, 101)], LIGHT, 1)
        paw_x, paw_y = (22, 85) if catch else (36 - lean // 2, 94)
    else:
        paw_x, paw_y = (39, 95) if tuck else (31, 94)
    poly(p, [(paw_x, paw_y + 1), (paw_x + 4, paw_y - 2), (paw_x + 10, paw_y - 2),
             (paw_x + 13, paw_y + 1), (paw_x + 13, paw_y + 6), (paw_x, paw_y + 6)], INK)
    fill(p, paw_x + 3, paw_y, 7, 5, LIGHT)
    fill(p, paw_x + 6, paw_y + 3, 1, 2, SHADE)


# (pose, move, compress): settle into the rear view, then turn back through the profile.
TURN = [("front", 0, 0), ("front", -1, 0), ("side", -1, 1), ("side", 0, 2),
        ("side", 0, 1), ("back", 0, 0), ("back", 0, 1), ("back", 0, 2),
        ("back", 0, 3), ("back", 0, 4), ("back", 0, 4), ("back", 0, 3),
        ("back", 0, 2), ("back", 0, 1), ("back", 0, 0), ("back", 0, 0),
        ("side", 0, 1), ("side", 0, 2), ("side", 0, 1), ("front", 0, 0)]
# Follow the moving tail around in two arcs and then catch it with the front paw.
CHASE = [("front", 0, 0), ("front", 0, 1), ("side", 0, 0), ("side", -2, 2),
         ("side", -3, 5), ("back", -2, 5), ("back", -1, 7), ("mirror", 0, 6),
         ("mirror", 2, 5), ("mirror", 3, 2), ("front", 2, 1), ("side", 0, 5),
         ("side", -2, 7), ("back", -2, 7), ("back", 0, 5), ("mirror", 2, 4),
         ("mirror", 2, 2), ("front", 1, 1), ("catch", 1, 1), ("catch", 0, 0),
         ("catch", 0, 0), ("side", 0, 1), ("front", 0, 0), ("front", 0, 0)]


def frame(pose, shift, detail, chase):
    out = QImage(W, H, QImage.Format_ARGB32)
    out.fill(Qt.transparent)
    p = QPainter(out)
    p.translate(shift, 0)
    if pose == "front":
        front(p, detail)
    elif pose == "back":
        back(p, detail)
    else:
        if pose == "mirror":
            p.translate(W, 0)
            p.scale(-1, 1)
        profile(p, lean=detail, chase=chase, catch=pose == "catch", tuck=bool(detail))
    p.end()
    return out


for action, sequence in ((13, TURN), (25, CHASE)):
    sheet = QImage(4 * W, len(sequence) // 4 * H, QImage.Format_ARGB32)
    sheet.fill(Qt.transparent)
    painter = QPainter(sheet)
    for index, args in enumerate(sequence):
        painter.drawImage(index % 4 * W, index // 4 * H, frame(*args, action == 25))
    painter.end()
    assert sheet.save(str(ART / f"{action:02}.png"))

