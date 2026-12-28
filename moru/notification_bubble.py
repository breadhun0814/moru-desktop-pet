from . import i18n
from .i18n import tr
from PySide6.QtCore import QPointF, QRect, QRectF, Qt, Signal
from PySide6.QtGui import QColor, QLinearGradient, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget


class NotificationIcon(QWidget):
    def __init__(self, kind):
        super().__init__()
        self.kind = kind
        self.setFixedSize(32, 32)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setPen(Qt.NoPen)
        painter.setBrush(QColor("#eee4fc"))
        painter.drawRoundedRect(QRectF(0, 0, 32, 32), 12, 12)
        painter.setPen(QPen(QColor("#69469b"), 1.6, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
        painter.setBrush(Qt.NoBrush)
        if self.kind == "alarm":
            bell = QPainterPath(QPointF(9, 21))
            bell.quadTo(11.5, 19, 11.5, 14.5)
            bell.cubicTo(11.5, 8.5, 20.5, 8.5, 20.5, 14.5)
            bell.quadTo(20.5, 19, 23, 21)
            bell.closeSubpath()
            painter.drawPath(bell)
            painter.drawLine(QPointF(16, 8), QPointF(16, 10))
            painter.drawLine(QPointF(15, 24), QPointF(17, 24))
        elif self.kind == "download":
            painter.drawLine(QPointF(16, 8), QPointF(16, 18))
            arrow = QPainterPath(QPointF(12, 14.5))
            arrow.lineTo(16, 18.5)
            arrow.lineTo(20, 14.5)
            painter.drawPath(arrow)
            tray = QPainterPath(QPointF(8.5, 18))
            tray.lineTo(8.5, 22.5)
            tray.quadTo(8.5, 24, 10, 24)
            tray.lineTo(22, 24)
            tray.quadTo(23.5, 24, 23.5, 22.5)
            tray.lineTo(23.5, 18)
            painter.drawPath(tray)
        else:
            inbox = QPainterPath(QPointF(11, 10))
            inbox.lineTo(21, 10)
            inbox.lineTo(24, 16)
            inbox.lineTo(24, 22)
            inbox.lineTo(8, 22)
            inbox.lineTo(8, 16)
            inbox.closeSubpath()
            painter.drawPath(inbox)
            line = QPainterPath(QPointF(8, 16))
            line.lineTo(13, 16)
            line.lineTo(14, 18)
            line.lineTo(18, 18)
            line.lineTo(19, 16)
            line.lineTo(24, 16)
            painter.drawPath(line)


class NotificationBubble(QWidget):
    dismissed = Signal()
    snoozed = Signal()
    preferred_width = 310

    def __init__(self, title, message: str | QLabel, *, alarm=False, top, download_actions=None):
        flags = Qt.Tool | Qt.FramelessWindowHint | Qt.WindowDoesNotAcceptFocus
        super().__init__(None, flags | (Qt.WindowStaysOnTopHint if top else Qt.WindowType(0)))
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        is_download = download_actions is not None
        self.setWindowTitle(tr("모루 다운로드 마중") if is_download else tr("모루 알림"))
        self.tail_on_left = True
        self.tail_y = 0
        self.setStyleSheet("""
            QLabel#notificationTitle { color: #39264e; font-size: 11pt; font-weight: 700; }
            QLabel#notificationMessage, QLabel#searchFileName { color: #50445d; font-size: 10pt; }
            QPushButton { border: none; border-radius: 13px; padding: 6px 13px; font-size: 9pt; }
            QPushButton#notificationClose { background: transparent; color: #665574;
                border-radius: 14px; padding: 0; font-size: 15pt; }
            QPushButton#notificationClose:hover { background: #eee4f7; color: #39264e; }
            QPushButton#notificationSnooze, QPushButton#downloadOpenFolder { background: #eee7f6; color: #54416c; }
            QPushButton#notificationSnooze:hover, QPushButton#downloadOpenFolder:hover { background: #e4d7f1; }
            QPushButton#notificationConfirm, QPushButton#downloadOpenFile { background: #6b4a9d; color: white; font-weight: 700; }
            QPushButton#notificationConfirm:hover, QPushButton#downloadOpenFile:hover { background: #573681; }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(27, 18, 27, 23)
        layout.setSpacing(10)
        header = QHBoxLayout()
        header.setSpacing(9)
        icon = "download" if is_download else "alarm" if alarm else "inbox"
        header.addWidget(NotificationIcon(icon), 0, Qt.AlignTop)
        header.addWidget(self.text_label(title[:80], "notificationTitle"), 1)
        close = QPushButton("×", objectName="notificationClose")
        close.setFixedSize(28, 28)
        close.setAccessibleName(tr("다운로드 알림 닫기") if is_download else tr("알림 닫기"))
        close.clicked.connect(self.dismissed)
        header.addWidget(close, 0, Qt.AlignTop)
        layout.addLayout(header)
        layout.addWidget(message if isinstance(message, QLabel) else self.text_label(message[:260], "notificationMessage"))

        if is_download:
            layout.addLayout(download_actions)
        else:
            layout.addLayout(self.notification_actions(alarm))

    def notification_actions(self, alarm):
        actions = QHBoxLayout()
        actions.setSpacing(8)
        actions.addStretch()
        if alarm:
            snooze = QPushButton(tr("5분 뒤 다시"), objectName="notificationSnooze")
            snooze.clicked.connect(self.snoozed)
            actions.addWidget(snooze)
        confirm = QPushButton(tr("확인"), objectName="notificationConfirm")
        confirm.clicked.connect(self.dismissed)
        actions.addWidget(confirm)
        return actions

    @staticmethod
    def text_label(text, name):
        label = QLabel(objectName=name)
        label.setTextFormat(Qt.PlainText)
        label.setWordWrap(True)
        label.setText(text)
        return label

    def place_near(self, pet, area, avoid=None):
        width = min(self.preferred_width, area.width())
        self.setFixedWidth(width)
        self.adjustSize()
        right, left = area.right() - pet.right(), pet.left() - area.left()
        gap = 8
        on_right = right >= width + gap - 1 or (left < width + gap and right >= left)
        right_x, left_x = pet.right() + gap, pet.left() - width - gap
        x = right_x if on_right else left_x
        x = max(area.left(), min(x, area.right() + 1 - width))
        target_y = pet.top() + round(pet.height() * .32)
        y = target_y - self.height() + 31
        actual_y = max(area.top(), min(y, area.bottom() + 1 - self.height()))
        if avoid is not None and avoid.intersects(QRect(x, actual_y, width, self.height())):
            opposite_x = left_x if on_right else right_x
            opposite = QRect(opposite_x, actual_y, width, self.height())
            if area.contains(opposite) and not avoid.intersects(opposite):
                x, on_right = opposite_x, not on_right
            else:
                for next_y in (avoid.bottom() + 1 + gap, avoid.top() - self.height() - gap):
                    if area.contains(QRect(x, next_y, width, self.height())):
                        actual_y = next_y
                        break
        self.tail_on_left = on_right
        self.tail_y = min(self.height() - 31, max(36, target_y - actual_y))
        self.move(x, actual_y)
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        rect = QRectF(13, 5, self.width() - 26, self.height() - 14)
        y = self.tail_y
        tail = QPainterPath(QPointF(16, y - 12))
        tail.cubicTo(13, y - 5, 8, y - 1, 3, y + 2)
        tail.cubicTo(1, y + 4, 7, y + 6, 16, y + 3)
        tail.closeSubpath()
        if not self.tail_on_left:
            painter.translate(self.width(), 0)
            painter.scale(-1, 1)
        outline = QPainterPath()
        outline.addRoundedRect(rect, 21, 21)
        outline = outline.united(tail)

        painter.setPen(Qt.NoPen)
        painter.setBrush(QColor(46, 25, 67, 17))
        painter.drawPath(outline.translated(0, 5))
        painter.setBrush(QColor(46, 25, 67, 19))
        painter.drawPath(outline.translated(0, 3))
        fill = QLinearGradient(0, rect.top(), 0, rect.bottom())
        fill.setColorAt(0, QColor("#fffdfd"))
        fill.setColorAt(1, QColor("#f8f1fc"))
        painter.setBrush(fill)
        painter.setPen(QPen(QColor("#d5c2e8"), 1.25, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
        painter.drawPath(outline)
