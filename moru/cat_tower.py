from . import i18n
from .i18n import tr
from math import cos, exp, hypot, sin, tau

from PySide6.QtCore import QElapsedTimer, QPoint, QPointF, QRect, QRectF, Qt, QTimer, Signal
from PySide6.QtGui import QColor, QPainter, QPen, QPixmap, QPolygon, QTransform
from PySide6.QtWidgets import QAbstractButton, QApplication, QWidget


class CatFurniture(QWidget):
    drag_requested = Signal(QPoint, QPoint)
    drag_finished = Signal()

    def __init__(self, scale, top):
        super().__init__()
        self.setWindowTitle(tr(self.TITLE))
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        self.setCursor(Qt.OpenHandCursor)
        self.drag_origin = None
        self.drag_offset = QPoint()
        self.dragged = False
        self.art = self.make_art()
        self.configure(scale, top)

    def configure(self, scale, top):
        self.scale = scale
        self.setWindowFlags(Qt.Tool | Qt.FramelessWindowHint | Qt.WindowDoesNotAcceptFocus
                            | (Qt.WindowStaysOnTopHint if top else Qt.WindowType(0)))
        self.setFixedSize(self.WIDTH * scale, self.HEIGHT * scale)

    def perch(self):
        return self.mapToGlobal(QPoint(self.width() // 2, self.SEAT_Y * self.scale))

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.drawPixmap(self.rect(), self.art)

    def mousePressEvent(self, event):
        if event.button() != Qt.LeftButton:
            return super().mousePressEvent(event)
        self.drag_origin = event.globalPosition().toPoint()
        self.drag_offset = self.drag_origin - self.pos()
        self.setCursor(Qt.ClosedHandCursor)
        event.accept()

    def mouseMoveEvent(self, event):
        if self.drag_origin is None or not event.buttons() & Qt.LeftButton:
            return super().mouseMoveEvent(event)
        cursor = event.globalPosition().toPoint()
        if self.dragged or (cursor - self.drag_origin).manhattanLength() >= QApplication.startDragDistance():
            self.dragged = True
            self.drag_requested.emit(cursor - self.drag_offset, cursor)
        event.accept()

    def mouseReleaseEvent(self, event):
        if event.button() != Qt.LeftButton or self.drag_origin is None:
            return super().mouseReleaseEvent(event)
        if self.dragged:
            cursor = event.globalPosition().toPoint()
            self.drag_requested.emit(cursor - self.drag_offset, cursor)
            self.drag_finished.emit()
        self.reset_drag()
        event.accept()

    def hideEvent(self, event):
        self.reset_drag()
        super().hideEvent(event)

    def reset_drag(self):
        self.drag_origin = None
        self.dragged = False
        self.setCursor(Qt.OpenHandCursor)


class NapBell(QAbstractButton):
    def __init__(self, tower):
        super().__init__(tower)
        self.setObjectName("napBell")
        self.setAccessibleName(tr("낮잠 종"))
        self.setToolTip(tr("낮잠 종 · 모루 깨우기"))
        self.setCursor(Qt.PointingHandCursor)
        self.setFocusPolicy(Qt.NoFocus)
        self.ringing = False
        self.hide()

    def configure(self, scale):
        self.setGeometry(40 * scale, 14 * scale, 16 * scale, 17 * scale)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.scale(self.width() / 16, self.height() / 17)
        painter.setPen(Qt.NoPen)
        painter.fillRect(7, 0, 2, 4, QColor("#87594b"))
        painter.translate(8, 4)
        if self.ringing or self.isDown():
            painter.rotate(16)
        painter.translate(-8, -4)
        for points, color in (
            ([(7, 3), (9, 3), (9, 5), (11, 6), (12, 11), (14, 12),
              (14, 14), (10, 14), (9, 16), (7, 16), (6, 14), (2, 14),
              (2, 12), (4, 11), (5, 6), (7, 5)], "#674334"),
            ([(7, 6), (10, 6), (11, 11), (12, 12), (4, 12),
              (5, 11), (6, 7)], "#dfa954"),
            ([(6, 7), (7, 6), (8, 6), (8, 8), (7, 8), (7, 10),
              (6, 10)], "#ffe4a1"),
        ):
            painter.setBrush(QColor(color))
            painter.drawPolygon(QPolygon([QPoint(x, y) for x, y in points]))
        painter.fillRect(4, 12, 8, 1, QColor("#f6ce78"))
        painter.fillRect(7, 14, 2, 1, QColor("#c18646"))


class CatTower(CatFurniture):
    TITLE = "모루 캣타워"
    WIDTH = 56
    HEIGHT = 60
    SEAT_Y = 7

    def __init__(self, scale, top):
        super().__init__(scale, top)
        self.bell = NapBell(self)
        self.bell.configure(scale)

    def configure(self, scale, top):
        super().configure(scale, top)
        if hasattr(self, "bell"):
            self.bell.configure(scale)

    def set_bell(self, pose):
        self.bell.ringing = pose == "wake"
        self.bell.setEnabled(pose == "sleep")
        self.bell.setVisible(pose in ("sleep", "wake"))
        self.bell.update()

    def accepts(self, cursor, feet):
        scale = self.scale
        body = QRect(5 * scale, self.SEAT_Y * scale, 46 * scale, 50 * scale)
        cushion = QRect(5 * scale, 2 * scale, 46 * scale, 19 * scale)
        return body.contains(self.mapFromGlobal(cursor)) or cushion.contains(self.mapFromGlobal(feet))

    @classmethod
    def make_art(cls):
        art = QPixmap(cls.WIDTH, cls.HEIGHT)
        art.fill(Qt.transparent)
        painter = QPainter(art)

        def rect(x, y, width, height, color):
            painter.fillRect(x, y, width, height, QColor(color))

        def polygon(points, color):
            painter.setPen(Qt.NoPen)
            painter.setBrush(QColor(color))
            painter.drawPolygon(QPolygon([QPoint(x, y) for x, y in points]))

        outline = "#63403b"
        # Base and two-tone cubby walls.
        polygon([(5, 53), (46, 53), (53, 56), (53, 59), (4, 59), (3, 57)], outline)
        rect(5, 55, 43, 2, "#ce946a")
        rect(5, 57, 47, 1, "#9a604a")
        polygon([(8, 33), (43, 33), (51, 39), (51, 55), (48, 57), (8, 57)], outline)
        polygon([(9, 34), (42, 34), (49, 39), (14, 39)], "#e0ae7c")
        polygon([(43, 40), (50, 39), (50, 54), (46, 56), (43, 55)], "#a46b51")
        rect(9, 40, 35, 15, "#c48a60")
        rect(9, 39, 35, 1, "#f2c499")
        rect(9, 55, 37, 1, "#9c614d")
        polygon([(18, 54), (18, 47), (20, 44), (23, 42), (33, 42), (37, 44),
                 (39, 47), (39, 54)], "#a16a4c")
        polygon([(20, 54), (20, 47), (23, 44), (25, 43), (32, 43), (35, 45),
                 (37, 48), (37, 54)], "#493132")
        rect(22, 51, 14, 3, "#513636")
        rect(19, 54, 20, 1, "#e6ac7a")
        for x, y in ((11, 43), (13, 46), (10, 50), (16, 49), (41, 45),
                     (42, 49), (39, 53), (46, 43), (47, 50), (12, 53)):
            rect(x, y, 2, 1, "#d7a17a")

        # Rope-wrapped posts and their shadows below the cushion.
        rect(13, 12, 8, 25, outline)
        rect(34, 13, 8, 23, outline)
        rect(14, 14, 6, 22, "#d1a472")
        rect(35, 14, 6, 21, "#be865c")
        rect(15, 14, 1, 22, "#f0cf9a")
        rect(38, 14, 2, 21, "#a56c4f")
        for y in range(17, 36, 3):
            rect(14, y, 6, 1, "#a57854")
            rect(35, y, 6, 1, "#955d47")
            rect(15, y - 1, 3, 1, "#e5bf88")

        # Raised plush rim and the flat inner cushion where Moru sits.
        polygon([(10, 4), (15, 2), (41, 2), (47, 4), (51, 8), (51, 13), (48, 17),
                 (44, 19), (13, 19), (8, 17), (5, 13), (5, 8)], outline)
        polygon([(11, 5), (17, 3), (39, 3), (45, 5), (49, 8), (46, 11), (11, 11), (7, 8)], "#efbd8a")
        polygon([(13, 6), (19, 5), (37, 5), (44, 7), (44, 9), (14, 9)], "#b67a58")
        rect(16, 7, 26, 2, "#d5996a")
        polygon([(6, 9), (10, 10), (14, 12), (44, 12), (50, 9), (50, 13), (46, 17),
                 (43, 18), (14, 18), (9, 16), (6, 13)], "#be805e")
        rect(13, 12, 33, 2, "#d59a70")
        rect(15, 16, 27, 1, "#a66853")
        for x, y in ((8, 11), (11, 13), (16, 14), (21, 13), (34, 14), (42, 15), (47, 12)):
            rect(x, y, 2, 1, "#edb484")
        painter.end()
        return art


class CatWheel(CatFurniture):
    TITLE = "모루 캣휠"
    WIDTH = 64
    HEIGHT = 67
    SEAT_Y = 53

    def __init__(self, scale, top):
        super().__init__(scale, top)
        self.frame = 0
        self.rider = None
        self.spin = QTimer(self, interval=48, timeout=self.advance)

    def accepts(self, cursor, feet):
        for point in (cursor, feet):
            local = self.mapFromGlobal(point) - QPoint(32 * self.scale, 30 * self.scale)
            if local.x() ** 2 + local.y() ** 2 <= (28 * self.scale) ** 2:
                return True
        return False

    def set_running(self, running, rider=None):
        self.rider = rider if running else None
        if running:
            self.spin.start()
        else:
            self.spin.stop()

    def advance(self):
        # The wheel must stay still while the rider is settling onto the tread.
        if self.rider is not None and self.rider.landing_tick is not None:
            return
        self.frame = (self.frame + 1) % 12
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.drawPixmap(self.rect(), self.art)
        painter.scale(self.scale, self.scale)
        for index in range(18):
            angle = tau * (index - self.frame / 12) / 18
            x = round(31.5 + cos(angle) * 26)
            y = round(30 + sin(angle) * 26)
            painter.fillRect(x, y, 2, 1, QColor("#b29a7e" if index % 3 else "#f3d8a7"))

    @classmethod
    def make_art(cls):
        art = QPixmap(cls.WIDTH, cls.HEIGHT)
        art.fill(Qt.transparent)
        painter = QPainter(art)
        painter.setPen(Qt.NoPen)
        for x, y, width, height, color in (
            (1, 0, 62, 61, "#554039"), (2, 1, 60, 59, "#a37e5e"),
            (3, 2, 57, 56, "#e1ba88"), (5, 4, 53, 52, "#ffe1af"),
            (7, 5, 50, 51, "#957055"), (8, 7, 48, 48, "#584238"),
            (10, 8, 44, 45, "#765944"),
        ):
            painter.setBrush(QColor(color))
            painter.drawEllipse(x, y, width, height)
        painter.setCompositionMode(QPainter.CompositionMode_Clear)
        painter.drawEllipse(11, 9, 42, 43)
        painter.setCompositionMode(QPainter.CompositionMode_SourceOver)
        for points, color in (
            ([(9, 55), (16, 54), (49, 54), (55, 56), (59, 64), (57, 66), (7, 66), (5, 64)], "#62483e"),
            ([(10, 56), (53, 56), (57, 64), (7, 64)], "#d8ad7f"),
            ([(11, 56), (52, 56), (53, 58), (10, 58)], "#f9d7a8"),
            ([(8, 63), (56, 63), (57, 64), (7, 64)], "#ad8164"),
        ):
            painter.setBrush(QColor(color))
            painter.drawPolygon(QPolygon([QPoint(x, y) for x, y in points]))
        for x, y in ((13, 60), (17, 58), (47, 58), (51, 61), (19, 4), (44, 4), (5, 21), (57, 21)):
            painter.fillRect(x, y, 1, 1, QColor("#866b57"))
        painter.end()
        return art


class CatHammock(CatFurniture):
    TITLE = "모루 흔들 해먹"
    WIDTH, HEIGHT = 82, 52
    SEAT_Y = 29
    MAX_ANGLE = 15
    FREQUENCY = tau / 1.25
    DAMPING = 1.05
    CLOTH = QRectF(14, 16, 54, 26)
    swayed = Signal(float)

    def __init__(self, scale, top):
        super().__init__(scale, top)
        self.angle = 0.0
        self.pull_origin = None
        self.release_angle = 0.0
        self.release_velocity = 0.0
        self.clock = QElapsedTimer()
        self.swing = QTimer(self, interval=16, timerType=Qt.PreciseTimer, timeout=self.advance_swing)
        self.setToolTip(tr("천을 옆으로 밀었다 놓으면 흔들려요. 받침대를 잡으면 옮길 수 있어요."))

    def cloth_transform(self):
        center = self.WIDTH / 2
        return QTransform().translate(center, 7).rotate(self.angle).translate(-center, -7)

    def perch(self):
        seat = self.cloth_transform().map(QPointF(self.WIDTH / 2, self.SEAT_Y))
        return self.mapToGlobal((seat * self.scale).toPoint())

    def cloth_contains(self, point):
        inverse, _ = self.cloth_transform().inverted()
        return self.CLOTH.contains(inverse.map(point / self.scale))

    def accepts(self, cursor, feet):
        return any(self.cloth_contains(QPointF(self.mapFromGlobal(point))) for point in (cursor, feet))

    def set_angle(self, angle):
        self.angle = angle
        self.swayed.emit(angle)
        self.update()

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton and self.cloth_contains(event.position()):
            self.swing.stop()
            self.pull_origin = event.globalPosition().x()
            self.release_angle = self.angle
            self.setCursor(Qt.ClosedHandCursor)
            event.accept()
            return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self.pull_origin is not None and event.buttons() & Qt.LeftButton:
            self.pull_to(event.globalPosition().x())
            event.accept()
            return
        super().mouseMoveEvent(event)

    def pull_to(self, x):
        angle = self.release_angle - (x - self.pull_origin) / (1.9 * self.scale)
        self.set_angle(max(-self.MAX_ANGLE, min(self.MAX_ANGLE, angle)))

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton and self.pull_origin is not None:
            x = event.globalPosition().x()
            self.pull_to(x)
            moved = abs(x - self.pull_origin) >= QApplication.startDragDistance()
            side = 1 if event.position().x() < self.width() / 2 else -1
            self.pull_origin = None
            self.release_angle = self.angle
            self.release_velocity = 0 if moved else side * 33
            self.setCursor(Qt.OpenHandCursor)
            self.clock.start()
            self.swing.start()
            event.accept()
            return
        super().mouseReleaseEvent(event)

    def advance_swing(self):
        elapsed = self.clock.elapsed() / 1000
        decay = exp(-self.DAMPING * elapsed)
        sine_amplitude = (self.release_velocity + self.DAMPING * self.release_angle) / self.FREQUENCY
        if decay * hypot(self.release_angle, sine_amplitude) < .22:
            self.swing.stop()
            self.set_angle(0.0)
        else:
            phase = self.FREQUENCY * elapsed
            self.set_angle(decay * (self.release_angle * cos(phase) + sine_amplitude * sin(phase)))

    def hideEvent(self, event):
        self.pull_origin = None
        self.swing.stop()
        self.set_angle(0.0)
        super().hideEvent(event)

    @classmethod
    def make_art(cls):
        art = QPixmap(cls.WIDTH, cls.HEIGHT)
        art.fill(Qt.transparent)
        painter = QPainter(art)
        for x, width, y, height, color in (
            (4, 74, 48, 2, "#b8a194"), (5, 21, 45, 4, "#644443"),
            (56, 21, 45, 4, "#644443"), (9, 7, 8, 38, "#624541"),
            (66, 7, 8, 38, "#624541"), (11, 3, 9, 37, "#cb956b"),
            (68, 3, 9, 37, "#cb956b"), (11, 1, 11, 33, "#ecc196"),
            (68, 1, 11, 33, "#ecc196"), (8, 9, 7, 3, "#d5a079"),
            (65, 9, 7, 3, "#d5a079"), (7, 17, 46, 1, "#e4af81"),
            (58, 17, 46, 1, "#e4af81"), (12, 2, 13, 2, "#76535c"),
            (68, 2, 13, 2, "#76535c"),
        ):
            painter.fillRect(x, y, width, height, QColor(color))
        painter.end()
        return art

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.drawPixmap(self.rect(), self.art)
        painter.scale(self.scale, self.scale)
        cloth = self.cloth_transform()
        for post, end in ((QPointF(13, 14), QPointF(18, 20)), (QPointF(69, 14), QPointF(64, 20))):
            painter.setPen(QPen(QColor("#684c54"), 3))
            painter.drawLine(post, cloth.map(end))
            painter.setPen(QPen(QColor("#e8baa7"), 1))
            painter.drawLine(post, cloth.map(end))
        painter.setWorldTransform(cloth, True)
        painter.setPen(Qt.NoPen)
        for points, color in (
            ([(16, 19), (20, 18), (24, 23), (30, 26), (41, 28), (52, 26), (58, 23),
              (62, 18), (66, 19), (62, 28), (56, 34), (48, 38), (34, 38), (26, 34), (20, 28)], "#614661"),
            ([(18, 20), (23, 24), (30, 28), (41, 30), (52, 28), (59, 24), (64, 20),
              (60, 29), (54, 34), (46, 36), (36, 36), (28, 34), (22, 29)], "#aa799c"),
            ([(20, 22), (27, 27), (35, 30), (47, 30), (55, 27), (62, 22),
              (59, 27), (54, 30), (46, 33), (36, 33), (28, 30), (23, 27)], "#ecbbc8"),
        ):
            painter.setBrush(QColor(color))
            painter.drawPolygon(QPolygon([QPoint(x, y) for x, y in points]))
        for x, y in ((27, 31), (32, 34), (38, 35), (43, 35), (48, 34), (53, 32)):
            painter.fillRect(x, y, 2, 1, QColor("#f3d1ce"))


class CatTunnel(CatFurniture):
    TITLE = "모루 터널"
    WIDTH = 122
    HEIGHT = 43
    SEAT_Y = 36
    tapped = Signal()

    def __init__(self, scale, top):
        super().__init__(scale, top)
        self.ripple = None
        self.setToolTip(tr("클릭해서 모루 부르기 · 잡고 끌어서 옮기기"))

    def configure(self, scale, top):
        super().configure(max(1, scale - 1), top)

    def fit(self, pet_scale, screen_width):
        room = max(0, screen_width - 2 * 44 * pet_scale)
        self.scale = max(1, min(pet_scale - 1, room // self.WIDTH))
        self.setFixedSize(self.WIDTH * self.scale, self.HEIGHT * self.scale)

    def mouth(self, side):
        return self.mapToGlobal(QPoint((16 if side < 0 else 106) * self.scale, self.SEAT_Y * self.scale))

    def mouseReleaseEvent(self, event):
        clicked = (event.button() == Qt.LeftButton and self.drag_origin is not None
                   and not self.dragged and self.rect().contains(event.position().toPoint()))
        super().mouseReleaseEvent(event)
        if clicked:
            self.tapped.emit()

    def set_ripple(self, position):
        if self.ripple != position:
            self.ripple = position
            self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.drawPixmap(self.rect(), self.art)
        if self.ripple is not None:
            painter.scale(self.scale, self.scale)
            x = 27 + self.ripple
            for dx, dy, width in ((-5, 0, 3), (-2, -2, 4), (2, -2, 4), (6, 0, 3)):
                painter.fillRect(x + dx, 8 + dy, width, 1, QColor("#e9cabb"))

    @classmethod
    def make_art(cls):
        art = QPixmap(cls.WIDTH, cls.HEIGHT)
        art.fill(Qt.transparent)
        painter = QPainter(art)
        painter.setPen(Qt.NoPen)

        def shape(points, color):
            painter.setBrush(QColor(color))
            painter.drawPolygon(QPolygon([QPoint(x, y) for x, y in points]))

        def ring(x):
            for dx, y, width, height, color in (
                (0, 4, 29, 36, "#564154"), (1, 5, 27, 34, "#bc8a84"),
                (3, 7, 23, 31, "#e3b6a4"), (5, 9, 19, 26, "#986b72"),
                (7, 11, 15, 22, "#493748"), (8, 13, 13, 18, "#352c40"),
            ):
                painter.setBrush(QColor(color))
                painter.drawEllipse(x + dx, y, width, height)
            painter.fillRect(x + 9, 31, 11, 2, QColor("#715163"))
            painter.fillRect(x + 10, 34, 9, 1, QColor("#edc6af"))

        shape([(10, 34), (111, 34), (118, 39), (109, 41), (9, 41), (3, 39)], "#615067")
        shape([(14, 5), (33, 5), (53, 2), (73, 3), (94, 6), (107, 5), (112, 10),
               (112, 33), (106, 38), (91, 38), (69, 40), (49, 39), (31, 37), (14, 39)], "#584959")
        shape([(14, 7), (34, 7), (53, 4), (72, 5), (93, 8), (107, 7), (110, 11),
               (110, 32), (105, 36), (89, 36), (68, 38), (49, 37), (30, 35), (14, 37)], "#947186")
        shape([(19, 10), (36, 10), (54, 7), (69, 8), (95, 11), (105, 10), (109, 14),
               (107, 23), (93, 24), (69, 23), (52, 24), (32, 24), (18, 23)], "#bb98a0")
        shape([(18, 27), (38, 28), (56, 26), (77, 29), (99, 28), (109, 24), (109, 30),
               (103, 34), (89, 34), (70, 36), (51, 35), (32, 33), (19, 35)], "#805d78")
        for x, y in ((33, 7), (54, 4), (75, 5), (94, 8)):
            shape([(x, y), (x + 3, y), (x + 1, y + 11), (x + 2, y + 24),
                   (x + 4, y + 28), (x + 1, y + 30), (x - 1, y + 25), (x - 2, y + 12)], "#d8aeb0")
            painter.fillRect(x + 2, y + 13, 1, 8, QColor("#694d69"))
        ring(1)
        ring(92)
        painter.end()
        return art


class CatTeaser(CatFurniture):
    TITLE = "모루 깃털 장난감"
    WIDTH = 53
    HEIGHT = 47
    SEAT_Y = 37

    def __init__(self, scale, top):
        super().__init__(scale, top)
        self.setToolTip(tr("왼쪽 버튼으로 잡고 끌어 모루와 놀아 주세요."))
        self.caught = False

    def configure(self, scale, top):
        super().configure(max(1, scale - 1), top)

    def lure(self):
        return self.mapToGlobal(QPoint(14 * self.scale, 36 * self.scale))

    def set_caught(self, caught):
        if self.caught != caught:
            self.caught = caught
            self.update()

    def paintEvent(self, event):
        if not self.caught:
            super().paintEvent(event)
            return
        painter = QPainter(self)
        painter.drawPixmap(self.rect(), self.art)
        painter.scale(self.scale, self.scale)
        for x, y in ((2, 34), (12, 44), (24, 40)):
            painter.fillRect(x, y - 1, 1, 3, QColor("#c67e48"))
            painter.fillRect(x - 1, y, 3, 1, QColor("#f1c471"))

    @classmethod
    def make_art(cls):
        art = QPixmap(cls.WIDTH, cls.HEIGHT)
        art.fill(Qt.transparent)
        painter = QPainter(art)

        def line(points, color, width=1):
            painter.setPen(QPen(QColor(color), width, Qt.SolidLine, Qt.SquareCap, Qt.MiterJoin))
            painter.drawPolyline(QPolygon([QPoint(x, y) for x, y in points]))

        def polygon(points, color):
            painter.setPen(Qt.NoPen)
            painter.setBrush(QColor(color))
            painter.drawPolygon(QPolygon([QPoint(x, y) for x, y in points]))

        line([(27, 4), (18, 5), (11, 8), (7, 13), (6, 20), (9, 26), (9, 31)], "#5c4540")
        line([(27, 5), (47, 33)], "#463338", 3)
        line([(27, 4), (47, 32)], "#a07762")
        line([(46, 31), (51, 40)], "#7c3543", 5)
        line([(46, 31), (51, 39)], "#db6671", 3)
        line([(45, 31), (48, 37)], "#f39b8b")
        polygon([(7, 19), (10, 18), (13, 20), (14, 23), (12, 26), (9, 28), (6, 26), (5, 23)], "#885940")
        polygon([(7, 20), (10, 20), (12, 22), (11, 25), (8, 25), (6, 23)], "#ca9164")
        polygon([(8, 29), (11, 30), (12, 35), (9, 40), (4, 44), (1, 43), (5, 40), (6, 35)], "#774e45")
        polygon([(10, 31), (13, 32), (16, 35), (21, 37), (22, 40), (17, 40), (13, 38), (10, 36)], "#9d604a")
        polygon([(11, 31), (14, 30), (18, 31), (22, 34), (26, 34), (25, 36), (20, 37), (15, 35)], "#ba7d56")
        line([(10, 32), (8, 37), (5, 41)], "#edbb86")
        line([(12, 33), (17, 36), (20, 37)], "#efba80")
        line([(14, 32), (19, 33), (24, 35)], "#f5cf9c")
        line([(8, 30), (11, 31)], "#c65160", 2)
        painter.end()
        return art


class CatBall(CatFurniture):
    TITLE = "모루 공 장난감"
    WIDTH = 16
    HEIGHT = 17
    SEAT_Y = 40
    grabbed = Signal()

    def __init__(self, scale, top):
        super().__init__(scale, top)
        self.angle = 0.0
        self.setToolTip(tr("왼쪽 버튼으로 잡아 밀고 놓으면 공이 굴러가요."))

    def configure(self, scale, top):
        super().configure(max(2, scale - 1), top)

    def mousePressEvent(self, event):
        super().mousePressEvent(event)
        if event.button() == Qt.LeftButton:
            self.grabbed.emit()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.drawPixmap(self.rect(), self.art)
        painter.scale(self.scale, self.scale)
        for offset, radius in ((0.0, 3), (2.1, 4), (4.2, 3)):
            x = round(7.5 + cos(self.angle + offset) * radius)
            y = round(7.5 + sin(self.angle + offset) * radius)
            painter.fillRect(x, y, 2, 1, QColor("#f3dff1"))
            painter.fillRect(x, y + 1, 1, 1, QColor("#c387b8"))

    @classmethod
    def make_art(cls):
        art = QPixmap(cls.WIDTH, cls.HEIGHT)
        art.fill(Qt.transparent)
        painter = QPainter(art)
        painter.setPen(Qt.NoPen)
        for x, y, width, height, color in (
            (1, 13, 14, 3, "#755767"), (0, 0, 16, 15, "#55415a"),
            (1, 1, 14, 13, "#b36a9b"), (2, 1, 12, 11, "#d98eb6"),
            (2, 2, 8, 7, "#f1b1d0"), (3, 2, 5, 3, "#fbd1e2"),
        ):
            painter.setBrush(QColor(color))
            painter.drawEllipse(x, y, width, height)
        painter.end()
        return art
