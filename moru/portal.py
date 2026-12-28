from __future__ import annotations

from .i18n import tr
from dataclasses import dataclass
from math import cos, hypot, sin, tau

from PySide6.QtCore import QPoint, QRect, Qt
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import QWidget


RING_WIDTH, RING_HEIGHT = 34, 45
RING_FOOT = 39


@dataclass(frozen=True)
class PortalPath:
    entrance: QPoint
    exit: QPoint
    direction: int


def gate_bounds(gate, scale):
    return QRect(gate - QPoint(RING_WIDTH // 2 * scale, RING_FOOT * scale),
                 gate + QPoint((RING_WIDTH // 2) * scale - 1, (RING_HEIGHT - RING_FOOT) * scale - 1))


def plan_portal(area, pet, scale, direction, blockers, rng):
    working = area.adjusted(3 * scale, 3 * scale, -3 * scale, -3 * scale)
    top = working.top() + 40 * scale
    bottom = working.bottom() - (RING_HEIGHT - RING_FOOT) * scale + 1
    if top > bottom:
        return None
    feet_y = max(top, min(pet.top() + 40 * scale, bottom))
    for facing in (direction, -direction):
        edge = pet.right() + 1 if facing > 0 else pet.left()
        for gap in (18, 12, 26):
            entrance = QPoint(edge + facing * gap * scale, feet_y)
            ring = gate_bounds(entrance, scale)
            if working.contains(ring) and all(not ring.intersects(blocker) for blocker in blockers):
                break
        else:
            continue

        left = working.left() + (17 if facing > 0 else 49) * scale
        right = working.right() - (49 if facing > 0 else 17) * scale + 1
        if left > right:
            continue
        distance = min(90 * scale, max(50 * scale, min(working.width(), working.height()) // 4))
        for _ in range(36):
            exit_gate = QPoint(rng.randint(left, right), rng.randint(top, bottom))
            delta = exit_gate - entrance
            if hypot(delta.x(), delta.y()) < distance:
                continue
            landing = QRect(exit_gate.x() + (5 if facing > 0 else -49) * scale,
                            exit_gate.y() - 40 * scale, pet.width(), pet.height())
            clear = gate_bounds(exit_gate, scale).united(landing)
            if not clear.intersects(ring) and all(not clear.intersects(blocker) for blocker in blockers):
                return PortalPath(entrance, exit_gate, facing)
    return None


class PortalRing(QWidget):
    def __init__(self, gate, scale, top, *, is_exit=False):
        flags = Qt.Tool | Qt.FramelessWindowHint | Qt.WindowDoesNotAcceptFocus | Qt.WindowTransparentForInput
        super().__init__(None, flags | (Qt.WindowStaysOnTopHint if top else Qt.WindowType(0)))
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        self.setWindowTitle(tr("모루 포탈 출구") if is_exit else tr("모루 포탈 입구"))
        self.setGeometry(gate_bounds(gate, scale))
        self.scale = scale
        self.is_exit = is_exit
        self.openness = 0.0
        self.phase = 0.0

    def show_progress(self, openness, phase):
        self.openness = max(0.0, min(1.0, openness))
        self.phase = phase
        self.setVisible(self.openness > .025)
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.scale(self.scale, self.scale)
        painter.translate(17, 22)
        painter.scale(.12 + .88 * self.openness, .48 + .52 * self.openness)
        painter.setOpacity(self.openness)
        outer, line, light = (("#386679", "#74c5bd", "#daf7df") if self.is_exit else
                              ("#593b83", "#b381ed", "#f5d9ff"))
        painter.setPen(QPen(QColor(outer), 4))
        painter.setBrush(QColor("#362944"))
        painter.drawEllipse(-12, -17, 24, 34)
        painter.setPen(QPen(QColor(line), 2))
        painter.setBrush(Qt.NoBrush)
        painter.drawEllipse(-12, -17, 24, 34)
        painter.setOpacity(self.openness * .5)
        painter.setPen(QPen(QColor(light), 1))
        painter.drawEllipse(-9, -14, 18, 28)
        painter.setOpacity(self.openness)
        for index in range(7):
            angle = self.phase * tau + index * tau / 7
            x, y = round(13.5 * cos(angle)), round(18.5 * sin(angle))
            painter.fillRect(x, y, 2 if index % 3 == 0 else 1, 2, QColor(light))
