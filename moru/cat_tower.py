from math import cos, sin, tau

from PySide6.QtCore import QPoint, QRect, Qt, QTimer, Signal
from PySide6.QtGui import QColor, QPainter, QPen, QPixmap, QPolygon
from PySide6.QtWidgets import QApplication, QWidget


class CatFurniture(QWidget):
    drag_requested = Signal(QPoint, QPoint)
    drag_finished = Signal()

    def __init__(self, scale, top):
        super().__init__()
        self.setWindowTitle(self.TITLE)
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


class CatTower(CatFurniture):
    TITLE = "모루 캣타워"
    WIDTH = 56
    HEIGHT = 60
    SEAT_Y = 7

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
        self.spin = QTimer(self, interval=48, timeout=self.advance)

    def accepts(self, cursor, feet):
        for point in (cursor, feet):
            local = self.mapFromGlobal(point) - QPoint(32 * self.scale, 30 * self.scale)
            if local.x() ** 2 + local.y() ** 2 <= (28 * self.scale) ** 2:
                return True
        return False

    def set_running(self, running):
        if running:
            self.spin.start()
        else:
            self.spin.stop()

    def advance(self):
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


class CatTeaser(CatFurniture):
    TITLE = "모루 깃털 장난감"
    WIDTH = 53
    HEIGHT = 47
    SEAT_Y = 37

    def __init__(self, scale, top):
        super().__init__(scale, top)
        self.setToolTip("왼쪽 버튼으로 잡고 끌어 모루와 놀아 주세요.")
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
        self.setToolTip("왼쪽 버튼으로 잡아 밀고 놓으면 공이 굴러가요.")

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
