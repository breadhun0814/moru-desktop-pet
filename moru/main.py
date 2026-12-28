from __future__ import annotations

from . import i18n
from .i18n import tr
import ctypes
import json
from math import ceil, hypot, pi, sin
import os
import random
import re
import subprocess
import sys
import time
import uuid
from collections import deque
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, replace
from datetime import date, datetime, timedelta
from pathlib import Path
from threading import Event

from PySide6.QtCore import QAbstractNativeEventFilter, QEvent, QFileInfo, QFileSystemWatcher, QLocale, QPoint, QRect, QSignalBlocker, QSize, Qt, QTimer, QUrl, QVariantAnimation, Signal, QObject
from PySide6.QtGui import QColor, QCursor, QDesktopServices, QFont, QFontDatabase, QIcon, QPainter, QPainterPath, QPalette, QTextOption, QWindow
from PySide6.QtWidgets import (
    QApplication, QCheckBox, QComboBox, QDialog, QFileDialog, QFileIconProvider, QFormLayout, QFrame, QGroupBox, QHBoxLayout, QInputDialog,
    QLabel, QListWidget, QListWidgetItem, QMenu, QPlainTextEdit, QPushButton, QScrollArea, QSizePolicy, QSlider, QSpinBox, QTextEdit,
    QSystemTrayIcon, QVBoxLayout, QWidget,
)

from .alarms import alarm_timestamp, next_occurrence, parse_alarm
from .ball_motion import BallRoll
from . import maltese
from .music import Music
from .cat_tower import CatBall, CatHammock, CatTeaser, CatTower, CatTunnel, CatWheel
from .chatgpt import ChatGPTError, Subscription
from .desktop_layout import DesktopLayoutError, IconMove, desktop_monitor_device, plan_desktop_move, place_desktop_icon
from .dialogue import ACTIONS, Command, Result, build_graph, cat_speech, invoke, parse, pet_reply
from .downloads import DownloadTracker, read_downloads
from .filename_embeddings import FilenameEmbeddings, model_pack
from .library import FILE_SEARCH_ORDERS, Cancelled, check, downloads_path, local_drives, personal_folders, scan, system_search_exclusions
from .natural_speech import MODEL_URL as NATURAL_MODEL_URL, PACK_NAME as NATURAL_PACK_NAME, NaturalSpeech
from .natural_speech import install_pack as install_natural_pack, pack_ready as natural_pack_ready
from .notification_bubble import NotificationBubble
from .notifications import WindowsNotifications
from .pet import HAMMOCK_SEAT, LANDING_CONTACT_FRAME, LANDING_TICKS_PER_FRAME, IconGhost, Pet, desktop_icon_at
from .portal import PortalPath, PortalRing, plan_portal
from .reminder_dialog import ReminderDialog
from .reminders import countdown, date_label, matching_reminders, read_reminders, reminder_query

PROJECT = Path(__file__).resolve().parent.parent
EXAMPLES = (PROJECT / "examples").resolve()
ROAM_IDLE_MS = 30_000
PRANK_INTERVAL_MS = 20_000
TOWER_WAKE_PART = .44
TUNNEL_SNIFF_END = 640
TUNNEL_ENTER_END = 1210
TUNNEL_INSIDE_END = 1850
TUNNEL_PEEK_END = 2720
TUNNEL_EXIT_END = 3240
PORTAL_CHANCE = .14
PORTAL_COOLDOWN = 45
CHAT_WIDTH = 500
CHAT_HEIGHT = 535
CHAT_MIN_SIZE = QSize(360, 380)
CHAT_MAX_SIZE = QSize(2400, 1600)
CHAT_MIN_OPACITY = 55
SPEECH_STYLES = {
    "natural": ("자연스러운 한국어", 0.0),
    "cute": ("Windows · 부드럽게", 0.04),
    "plain": ("Windows · 기본", 0.0),
    "calm": ("Windows · 차분하게", -0.06),
}
SPEECH_SAMPLE = "안녕! 나 모루야. 오늘도 옆에 있을게냥.\n\n뭐부터 해 볼까?"


@dataclass(frozen=True)
class IconDisplay:
    device: str
    qt_name: str


@dataclass
class IconTrip:
    ghost: IconGhost
    move: IconMove
    device: str
    screen: object
    start: QPoint
    pickup: QPoint
    drop: QPoint
    destination: QPoint
    started: float
    prank: bool
    cross_screen: bool
    phase: str = ""


@dataclass
class FeatherPounce:
    phase: str
    started: float
    launch: QPoint
    landing: QPoint


@dataclass(frozen=True)
class TunnelTrip:
    origin: QPoint
    direction: int
    approach_ms: int


@dataclass(frozen=True)
class PortalTrip:
    path: PortalPath
    origin: QPoint
    entry_ring: PortalRing
    exit_ring: PortalRing
    resume_after: bool


STYLE = """
QDialog { background: #f7f6fb; color: #29253a; }
QDialog#moruChat { background: transparent; }
QGroupBox { background: white; border: 1px solid #e5dff0; border-radius: 10px; margin-top: 11px; padding: 12px 10px 7px; }
QGroupBox::title { subcontrol-origin: margin; left: 12px; padding: 0 4px; font-weight: 700; color: #514168; }
QCheckBox { spacing: 8px; }
QCheckBox::indicator, QListWidget::indicator {
    width: 16px; height: 16px; background: #ffffff; border: 1px solid #86769c; border-radius: 4px;
}
QCheckBox::indicator:unchecked:hover, QListWidget::indicator:unchecked:hover {
    background: #f4ecff; border-color: #664da0;
}
QCheckBox::indicator:checked, QListWidget::indicator:checked {
    background: #664da0; border-color: #664da0; image: url("@ASSET_UI@/check.png");
}
QCheckBox::indicator:indeterminate, QListWidget::indicator:indeterminate {
    background: #664da0; border-color: #664da0; image: url("@ASSET_UI@/partial-check.png");
}
QCheckBox::indicator:checked:hover, QCheckBox::indicator:indeterminate:hover,
QListWidget::indicator:checked:hover, QListWidget::indicator:indeterminate:hover {
    background: #513685; border-color: #513685;
}
QCheckBox::indicator:unchecked:disabled, QListWidget::indicator:unchecked:disabled {
    background: #f0edf4; border-color: #aaa1b4;
}
QCheckBox::indicator:checked:disabled, QCheckBox::indicator:indeterminate:disabled,
QListWidget::indicator:checked:disabled, QListWidget::indicator:indeterminate:disabled {
    background: #756783; border-color: #756783;
}
QComboBox { background: white; color: #2f293e; border: 1px solid #d9d0e8; border-radius: 7px; padding: 5px 25px 5px 8px; }
QComboBox::drop-down, QDateEdit::drop-down { width: 22px; border: none; background: #eee8fa; border-top-right-radius: 6px; border-bottom-right-radius: 6px; }
QComboBox::down-arrow, QDateEdit::down-arrow, QAbstractSpinBox::down-arrow { image: url("@ASSET_UI@/down.png"); width: 9px; height: 5px; }
QAbstractSpinBox::up-arrow { image: url("@ASSET_UI@/up.png"); width: 9px; height: 5px; }
QAbstractSpinBox::up-button, QAbstractSpinBox::down-button { width: 20px; background: #eee8fa; border: none; }
QAbstractSpinBox::up-button { border-top-right-radius: 6px; }
QAbstractSpinBox::down-button { border-bottom-right-radius: 6px; }
QComboBox QAbstractItemView { background: white; color: #2f293e; selection-background-color: #664da0; selection-color: white; }
QWidget { font-family: '@UI_FONT@'; font-size: 10pt; color: #2f293e; }
QLabel#title { font-size: 21pt; font-weight: 800; }
QLabel#sub, QLabel#status { color: #614f84; }
QLabel#status { background: #eee8fa; padding: 8px 10px; border-radius: 8px; }
QLabel#label { font-weight: 700; }
QFrame#card { background: #ffffff; border: 1px solid #e5dff0; border-radius: 11px; }
QFrame#userCard { background: #eee8fa; border-radius: 11px; }
QScrollArea { border: none; background: transparent; }
QWidget#messages, QWidget#viewport { background: transparent; }
QPlainTextEdit, QLineEdit, QAbstractSpinBox, QListWidget { background: #ffffff; border: 1px solid #d9d0e8; border-radius: 7px; padding: 6px; }
QDateEdit, QTimeEdit { padding-right: 26px; }
QPlainTextEdit:focus, QLineEdit:focus, QAbstractSpinBox:focus { border-color: #8064b1; }
QLineEdit:disabled, QAbstractSpinBox:disabled, QComboBox:disabled { background: #f1edf5; color: #706781; }
QTextEdit#chatMessage { background: transparent; border: none; padding: 0; }
QPushButton { background: #eeebf7; color: #42345b; border: none; border-radius: 7px; padding: 7px 11px; }
QPushButton:hover { background: #e5dcf4; }
QPushButton:disabled { color: #867d95; background: #f0edf3; }
QPushButton#send, QPushButton#choose { background: #664da0; color: white; font-weight: 700; }
QPushButton#send:hover, QPushButton#choose:hover { background: #513685; }
QPushButton#choose { padding: 2px 7px; font-size: 9pt; border-radius: 5px; }
QPushButton#choose:disabled { background: #d9d0e8; color: #6d6080; }
QFrame#fileResult { background: #ffffff; border-bottom: 1px solid #dcd2e9; }
QFrame#fileResult[alternate="true"] { background: #f8f4fc; }
QLabel#fileResultRank { color: #65557e; font-size: 9pt; }
QMenu { background: #fbf9ff; border: 1px solid #d7cee8; padding: 4px; }
QMenu::item { padding: 7px 24px 7px 12px; }
QMenu::item:selected { background: #e9ddfa; }
"""


def label(text, name="", selectable=False):
    widget = QLabel()
    widget.setTextFormat(Qt.PlainText)
    widget.setText(text)
    widget.setWordWrap(True)
    widget.setObjectName(name)
    if selectable:
        widget.setTextInteractionFlags(Qt.TextSelectableByMouse)
    return widget


class FileNameLabel(QLabel):
    def __init__(self, name):
        super().__init__()
        self.filename = name
        self.setObjectName("searchFileName")
        self.setTextFormat(Qt.PlainText)
        self.setText(name)
        self.setToolTip(name)
        self.setAccessibleName(name)
        self.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)

    def resizeEvent(self, event):
        self.setText(self.fontMetrics().elidedText(self.filename, Qt.ElideMiddle, self.contentsRect().width()))
        super().resizeEvent(event)


def button(text, callback, name=""):
    widget = QPushButton(text)
    widget.setAutoDefault(False)
    widget.setObjectName(name)
    widget.clicked.connect(callback)
    return widget


class FileSearchResults(QWidget):
    selected = Signal(object)
    more_requested = Signal(object)

    def __init__(self, first_page):
        super().__init__()
        self.pages = [first_page]
        self.page_index = 0
        self.loading = False
        self.reordering = False

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        self.rows_container = QWidget()
        self.rows = QVBoxLayout(self.rows_container)
        self.rows.setContentsMargins(0, 0, 0, 0)
        self.rows.setSpacing(0)
        self.rows.setAlignment(Qt.AlignTop)
        layout.addWidget(self.rows_container)

        self.navigation = QWidget()
        controls = QHBoxLayout(self.navigation)
        controls.setContentsMargins(0, 0, 0, 0)
        self.previous_button = button(tr("이전 10개"), self.previous_page, "previousFilePage")
        self.next_button = button(tr("다음 10개"), self.next_page, "nextFilePage")
        self.page_status = label("", "sub")
        self.page_status.setAlignment(Qt.AlignCenter)
        controls.addWidget(self.previous_button)
        controls.addWidget(self.page_status, 1)
        controls.addWidget(self.next_button)
        layout.addWidget(self.navigation)
        self.render_page()

    def render_page(self):
        page = self.pages[self.page_index]
        while self.rows.count():
            row = self.rows.takeAt(0).widget()
            row.hide()
            row.setParent(None)
            row.deleteLater()
        last_rank = page.offset + len(page.candidates)
        if not page.candidates:
            self.rows.addWidget(label(tr(page.message), "sub"))
        for rank, item in enumerate(page.candidates, page.offset + 1):
            doc = item.doc
            row = QFrame(objectName="fileResult")
            row.setProperty("alternate", rank % 2 == 0)
            details = QHBoxLayout(row)
            details.setContentsMargins(2, 1, 1, 1)
            details.setSpacing(8)
            number = QLabel(f"{rank}.", objectName="fileResultRank")
            number.setFixedWidth(max(23, number.fontMetrics().horizontalAdvance(f"{last_rank}.") + 4))
            number.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
            details.addWidget(number)
            filename = FileNameLabel(doc.path.name)
            if item.semantic:
                filename.setToolTip(doc.path.name + "\n" + tr("파일명의 뜻이 비슷해서 추천했어요."))
            details.addWidget(filename, 1)
            if page.search_order == "date":
                try:
                    stamp = datetime.fromtimestamp(doc.modified / 1_000_000_000).strftime("%Y-%m-%d")
                except (OSError, OverflowError, ValueError):
                    stamp = tr("날짜 없음")
                details.addWidget(label(stamp, "fileResultRank"))
            elif page.search_order == "size":
                details.addWidget(label(QLocale().formattedDataSize(doc.size), "fileResultRank"))
            choose = button(tr("선택"), lambda checked=False, doc=doc: self.selected.emit(doc), "choose")
            choose.setAccessibleName(f"{rank}. {doc.path.name} · {tr('선택')}")
            choose.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
            details.addWidget(choose)
            self.rows.addWidget(row)
        self.rows_container.setMinimumHeight(max(self.rows_container.minimumHeight(), self.rows.sizeHint().height()))
        self.navigation.setVisible(len(self.pages) > 1 or page.has_more)
        self.previous_button.setEnabled(self.page_index > 0)
        self.next_button.setEnabled(self.page_index + 1 < len(self.pages) or page.has_more)
        self.page_status.setText(f"{page.offset + 1}–{last_rank}" + ("번" if i18n.language == "ko" else "") if page.candidates else "")

    def previous_page(self):
        if not self.loading and self.page_index > 0:
            self.page_index -= 1
            self.render_page()

    def next_page(self):
        if self.loading:
            return
        if self.page_index + 1 < len(self.pages):
            self.page_index += 1
            self.render_page()
        elif self.pages[-1].has_more:
            self.loading = True
            self.previous_button.setEnabled(False)
            self.next_button.setEnabled(False)
            self.page_status.setText(tr("다음 목록 찾는 중…"))
            self.more_requested.emit(frozenset(item.doc.path for page in self.pages for item in page.candidates))

    def begin_reorder(self):
        self.loading = True
        self.reordering = True
        self.rows_container.setEnabled(False)
        self.previous_button.setEnabled(False)
        self.next_button.setEnabled(False)
        self.navigation.show()
        self.page_status.setText(tr("새 기준으로 정렬 중…"))

    def finish_page(self, result=None):
        self.loading = False
        reordering, self.reordering = self.reordering, False
        self.rows_container.setEnabled(True)
        if result is None:
            self.render_page()
            self.navigation.show()
            self.page_status.setText(tr("다시 시도해 주세요"))
            return
        if reordering:
            self.pages = [result]
            self.page_index = 0
        elif result.candidates:
            self.pages.append(result)
            self.page_index += 1
        else:
            self.pages[-1] = replace(self.pages[-1], has_more=False)
        self.render_page()


class Jobs(QObject):
    result = Signal(str, int, object, object)
    progress = Signal(str, int, str)

    def __init__(self):
        super().__init__()
        # Explorer needs STA. Never reuse workers initialized by media/WinRT jobs.
        self.desktop_pool = ThreadPoolExecutor(max_workers=1, thread_name_prefix="moru-desktop")
        self.pool = ThreadPoolExecutor(max_workers=4, thread_name_prefix="moru")
        self.active = {}
        self.counter = 0

    def start(self, channel, fn, with_progress=False):
        self.cancel(channel)
        self.counter += 1
        serial = self.counter
        cancel = Event()
        self.active[channel] = (serial, cancel)

        def run():
            value, error = None, None
            try:
                check(cancel)
                if with_progress:
                    value = fn(cancel, lambda stage: self.progress.emit(channel, serial, stage))
                else:
                    value = fn(cancel)
                check(cancel)
            except Exception as exc:
                error = exc
            self.result.emit(channel, serial, value, error)

        worker = self.desktop_pool if channel in ("desktop-layout", "desktop-drop") else self.pool
        worker.submit(run)

    def cancel(self, channel):
        pending = self.active.pop(channel, None)
        if pending:
            pending[1].set()

    def accept(self, channel, serial):
        if channel not in self.active or serial != self.active[channel][0]:
            return False
        self.active.pop(channel)
        return True

    def close(self):
        for channel in list(self.active):
            self.cancel(channel)
        self.desktop_pool.shutdown(cancel_futures=True, wait=False)
        self.pool.shutdown(cancel_futures=True, wait=False)


class Composer(QPlainTextEdit):
    send_requested = Signal()

    def __init__(self):
        super().__init__(placeholderText=tr("모루에게 할 말을 입력하세요"))
        self.composing = False
        self.setObjectName("chatInput")
        self.setAccessibleName(tr("대화 입력"))
        self.setWordWrapMode(QTextOption.WrapAtWordBoundaryOrAnywhere)
        self.setFixedHeight(70)

    def inputMethodEvent(self, event):
        self.composing = bool(event.preeditString())
        super().inputMethodEvent(event)

    def keyPressEvent(self, event):
        if (event.key() in (Qt.Key_Return, Qt.Key_Enter)
                and not self.composing and not event.modifiers() & Qt.ShiftModifier):
            self.send_requested.emit()
            event.accept()
            return
        super().keyPressEvent(event)


class MessageText(QTextEdit):
    def __init__(self, text):
        super().__init__(objectName="chatMessage", readOnly=True)
        self.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Fixed)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.setWordWrapMode(QTextOption.WrapAtWordBoundaryOrAnywhere)
        self.document().setDocumentMargin(0)
        self.document().documentLayout().documentSizeChanged.connect(self.update_height)
        self.setPlainText(text)
        self.update_height(self.document().size())

    def update_height(self, size):
        self.setFixedHeight(max(self.fontMetrics().height(), ceil(size.height())))

    def wheelEvent(self, event):
        event.ignore()


class ChatResizeGrip(QWidget):
    def __init__(self, chat):
        super().__init__(chat)
        self.chat = chat
        self.drag_start = None
        self.setFixedSize(20, 24)
        self.setCursor(Qt.SizeFDiagCursor)
        self.setAccessibleName(tr("대화창 크기 조절"))
        self.setToolTip(tr("모서리를 끌어서 대화창 크기를 조절해요."))

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setPen(QColor("#776092"))
        for span in (4, 8, 12):
            painter.drawLine(16 - span, 19, 16, 19 - span)

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.drag_start = (event.globalPosition().toPoint(), self.chat.size())
            event.accept()
        else:
            super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self.drag_start is None:
            return
        origin, size = self.drag_start
        offset = event.globalPosition().toPoint() - origin
        area = self.chat.screen().availableGeometry().adjusted(8, 8, -8, -8)
        room = QSize(area.right() - self.chat.x() + 1, area.bottom() - self.chat.y() + 1)
        next_size = QSize(size.width() + offset.x(), size.height() + offset.y())
        self.chat.resize(next_size.boundedTo(room).expandedTo(self.chat.minimumSize()))

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton and self.drag_start is not None:
            _, original_size = self.drag_start
            self.drag_start = None
            if self.chat.size() != original_size:
                self.chat.remember_grip_size()
            event.accept()
        else:
            super().mouseReleaseEvent(event)


class Chat(QDialog):
    submitted = Signal(str)

    def __init__(self, controller):
        super().__init__()
        self.controller = controller
        flags = Qt.Tool | Qt.FramelessWindowHint
        if controller.cfg["chat_always_on_top"]:
            flags |= Qt.WindowStaysOnTopHint
        self.setWindowFlags(flags)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setWindowTitle(tr("모루 · 대화하기"))
        self.setObjectName("moruChat")
        self.setMinimumSize(CHAT_MIN_SIZE)
        self.setMaximumSize(CHAT_MAX_SIZE)
        self.tail_y = 390
        self.changing_window_flags = False
        self.appearance_timer = QTimer(self, interval=300, singleShot=True, timeout=controller.save)
        controller.app.aboutToQuit.connect(self.save_appearance)
        self.resize(controller.cfg["chat_width"], controller.cfg["chat_height"])
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 14, 16, 14)
        header = QHBoxLayout()
        header.addWidget(label(tr("모루"), "title"), 1)
        self.appearance_button = button(tr("창 설정"), self.toggle_appearance, "chatAppearance")
        header.addWidget(self.appearance_button)
        header.addWidget(button(tr("설정"), controller.settings))
        close = button("×", self.close)
        close.setAccessibleName(tr("대화 닫기"))
        header.addWidget(close)
        layout.addLayout(header)
        self.appearance = QWidget()
        form = QFormLayout(self.appearance)
        form.setContentsMargins(0, 0, 0, 0)
        always_on_top = QCheckBox(tr("다른 창 위에 표시"), objectName="chatAlwaysOnTop")
        always_on_top.setChecked(controller.cfg["chat_always_on_top"])
        always_on_top.toggled.connect(self.change_always_on_top)
        form.addRow(always_on_top)
        opacity_row = QHBoxLayout()
        self.opacity_slider = QSlider(Qt.Horizontal, objectName="chatOpacity")
        self.opacity_slider.setRange(CHAT_MIN_OPACITY, 100)
        self.opacity_slider.setValue(controller.cfg["chat_opacity"])
        self.opacity_slider.setAccessibleName(tr("대화창 불투명도"))
        self.opacity_value = label("", "sub")
        opacity_row.addWidget(self.opacity_slider, 1)
        opacity_row.addWidget(self.opacity_value)
        form.addRow(tr("불투명도"), opacity_row)
        self.width_field = QSpinBox(minimum=CHAT_MIN_SIZE.width(), maximum=CHAT_MAX_SIZE.width(),
                                   value=controller.cfg["chat_width"], singleStep=20, objectName="chatWidth")
        self.height_field = QSpinBox(minimum=CHAT_MIN_SIZE.height(), maximum=CHAT_MAX_SIZE.height(),
                                    value=controller.cfg["chat_height"], singleStep=20, objectName="chatHeight")
        self.width_field.setKeyboardTracking(False)
        self.height_field.setKeyboardTracking(False)
        dimensions = QHBoxLayout()
        dimensions.addWidget(label(tr("너비")))
        dimensions.addWidget(self.width_field, 1)
        dimensions.addWidget(label(tr("높이")))
        dimensions.addWidget(self.height_field, 1)
        form.addRow(tr("크기"), dimensions)
        self.width_field.valueChanged.connect(self.change_dimensions)
        self.height_field.valueChanged.connect(self.change_dimensions)
        self.opacity_slider.valueChanged.connect(self.change_opacity)
        self.opacity_value.setText(f"{self.opacity_slider.value()}%")
        self.appearance.hide()
        layout.addWidget(self.appearance)
        self.setWindowOpacity(self.opacity_slider.value() / 100)
        self.current = label(tr("현재 자료 없음"), "sub")
        self.current.setObjectName("currentDocument")
        layout.addWidget(self.current)
        self.focus_clock = label("", "sub")
        self.focus_clock.setObjectName("focusClock")
        self.focus_clock.hide()
        layout.addWidget(self.focus_clock)
        self.status = label(tr("검색 자료 준비 중"), "status")
        self.status.setObjectName("indexStatus")
        layout.addWidget(self.status)
        self.scroll = QScrollArea(widgetResizable=True)
        self.scroll.viewport().setObjectName("viewport")
        self.messages = QWidget(objectName="messages")
        self.feed = QVBoxLayout(self.messages)
        self.feed.setContentsMargins(0, 6, 8, 6)
        self.feed.setAlignment(Qt.AlignTop)
        self.scroll.setWidget(self.messages)
        self.card_scroll_target = None
        self.card_scroll_timer = QTimer(self, interval=30, singleShot=True, timeout=self.scroll_to_card)
        scroll_bar = self.scroll.verticalScrollBar()
        scroll_bar.rangeChanged.connect(self.schedule_card_scroll)
        scroll_bar.actionTriggered.connect(self.release_card_scroll)
        scroll_bar.sliderPressed.connect(self.release_card_scroll)
        layout.addWidget(self.scroll, 1)
        actions = QHBoxLayout()
        self.mode = QComboBox(objectName="chatMode")
        self.mode.addItem(tr("내 PC"), "local")
        self.mode.addItem(tr("ChatGPT 대화"), "chatgpt")
        self.mode.setAccessibleName(tr("대화 모드"))
        self.mode.currentIndexChanged.connect(controller.refresh_chatgpt_hint)
        actions.addWidget(self.mode)
        self.chatgpt_hint = label("", "sub")
        actions.addWidget(self.chatgpt_hint, 1)
        search_order = QComboBox(objectName="fileSearchOrder")
        search_order.setAccessibleName(tr("파일 검색 기준"))
        search_order.setToolTip(tr("파일명으로 찾은 결과를 이름, 수정 날짜, 용량 기준으로 정렬해요."))
        for key, title in FILE_SEARCH_ORDERS.items():
            search_order.addItem(tr(title), key)
        search_order.setCurrentIndex(search_order.findData(controller.cfg["file_search_order"]))
        search_order.currentIndexChanged.connect(lambda: controller.change_file_search_order(search_order.currentData()))
        self.mode.currentIndexChanged.connect(lambda: search_order.setVisible(self.mode.currentData() == "local"))
        actions.addWidget(search_order)
        layout.addLayout(actions)
        self.input = Composer()
        self.input.send_requested.connect(self.send)
        layout.addWidget(self.input)
        compose = QHBoxLayout()
        compose.addWidget(label(tr("Shift+Enter 줄바꿈"), "sub"), 1)
        compose.addWidget(button(tr("보내기"), self.send, "send"))
        self.stop = button(tr("취소"), controller.cancel)
        self.stop.setEnabled(False)
        compose.addWidget(self.stop)
        compose.addWidget(ChatResizeGrip(self), 0, Qt.AlignBottom)
        layout.addLayout(compose)
        self.welcome = self.card(tr("모루"), tr("찾고 싶은 파일 이름을 입력해 달라냥"))

    def hideEvent(self, event):
        if not self.changing_window_flags:
            self.save_appearance()
        super().hideEvent(event)

    def enterEvent(self, event):
        self.update_opacity(hovered=True)
        super().enterEvent(event)

    def leaveEvent(self, event):
        self.update_opacity(hovered=False)
        super().leaveEvent(event)

    def toggle_appearance(self):
        self.appearance.setVisible(self.appearance.isHidden())
        self.update_opacity(hovered=self.underMouse())

    def change_always_on_top(self, enabled):
        self.controller.cfg["chat_always_on_top"] = enabled
        visible, geometry = self.isVisible(), self.geometry()
        self.changing_window_flags = True
        try:
            self.setWindowFlag(Qt.WindowStaysOnTopHint, enabled)
            self.setGeometry(geometry)
            if visible:
                self.show()
        finally:
            self.changing_window_flags = False
        self.appearance_timer.start()

    def update_opacity(self, *, hovered):
        opacity = 1 if hovered and self.appearance.isHidden() else self.opacity_slider.value() / 100
        self.setWindowOpacity(opacity)

    def change_opacity(self, value):
        self.opacity_value.setText(f"{value}%")
        self.controller.cfg["chat_opacity"] = value
        self.setWindowOpacity(value / 100)
        self.appearance_timer.start()

    def change_dimensions(self):
        self.controller.cfg.update(chat_width=self.width_field.value(), chat_height=self.height_field.value())
        self.controller.position_chat()
        self.appearance_timer.start()

    def remember_grip_size(self):
        with QSignalBlocker(self.width_field), QSignalBlocker(self.height_field):
            self.width_field.setValue(self.width())
            self.height_field.setValue(self.height())
        self.controller.cfg.update(chat_width=self.width_field.value(), chat_height=self.height_field.value())
        self.appearance_timer.start()

    def save_appearance(self):
        if self.appearance_timer.isActive():
            self.appearance_timer.stop()
            self.controller.save()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        fill = QColor("#f7f6fb")
        outline = QColor("#d7cce9")
        painter.setBrush(fill)
        painter.setPen(outline)
        painter.drawRoundedRect(QRect(15, 1, self.width() - 17, self.height() - 3), 17, 17)
        tail_y = min(self.tail_y, self.height() - 25)
        tail = QPainterPath()
        tail.moveTo(16, tail_y - 10)
        tail.quadTo(10, tail_y + 2, 2, tail_y + 9)
        tail.quadTo(11, tail_y + 10, 17, tail_y + 9)
        painter.drawPath(tail)
        painter.fillRect(15, tail_y - 9, 4, 18, fill)

    def send(self):
        text = self.input.toPlainText()
        if text.strip():
            if self.controller.waiting_for_chatgpt(text, self.mode.currentData()):
                self.status.setText(tr("앞 질문의 답변이 아직 진행 중이에요. 이 질문은 입력란에 남겨뒀어요."))
                return
            self.input.clear()
            self.submitted.emit(text)

    def card(self, title, text="", user=False, *, show_top=False):
        frame = QFrame(objectName="userCard" if user else "card")
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(12, 8, 12, 9)
        heading = label(title, "label")
        heading.setProperty("cardHeading", True)
        layout.addWidget(heading)
        if text:
            layout.addWidget(MessageText(text) if "\n" in text or len(text) > 160 else label(text, selectable=True))
        self.card_scroll_target = (frame, show_top)
        self.feed.addWidget(frame)
        self.schedule_card_scroll()
        return layout

    def schedule_card_scroll(self):
        if self.card_scroll_target is not None:
            self.card_scroll_timer.start()

    def scroll_to_card(self):
        if self.card_scroll_target is not None:
            frame, show_top = self.card_scroll_target
            scroll = self.scroll.verticalScrollBar()
            scroll.setValue(frame.y() if show_top or frame.height() > self.scroll.viewport().height() else scroll.maximum())

    def release_card_scroll(self):
        self.card_scroll_target = None
        self.card_scroll_timer.stop()


class ShowMoruHotkey(QAbstractNativeEventFilter):
    ID = 0x4D52

    def __init__(self, show):
        super().__init__()
        self.show = show

    def nativeEventFilter(self, event_type, message):
        from ctypes.wintypes import MSG
        if bytes(event_type) == b"windows_dispatcher_MSG":
            msg = MSG.from_address(int(message))
            if msg.message == 0x0312 and msg.wParam == self.ID:
                QTimer.singleShot(0, self.show)
                return True, 0
        return False, 0


class Controller(QObject):
    def __init__(self, app, config_dir=None, demo_icons=False):
        super().__init__()
        self.app = app
        # Match native controls to the same light surfaces as the app stylesheet.
        palette = QPalette(QColor("#eeebf7"), QColor("#f7f6fb"))
        for role, color in (
            (QPalette.WindowText, "#2f293e"), (QPalette.Text, "#2f293e"),
            (QPalette.Base, "#ffffff"), (QPalette.AlternateBase, "#f8f4fc"),
            (QPalette.ButtonText, "#42345b"), (QPalette.PlaceholderText, "#726881"),
            (QPalette.Highlight, "#664da0"), (QPalette.HighlightedText, "#ffffff"),
            (QPalette.ToolTipBase, "#fbf9ff"), (QPalette.ToolTipText, "#2f293e"),
        ):
            palette.setColor(role, QColor(color))
        for role in (QPalette.WindowText, QPalette.Text, QPalette.ButtonText):
            palette.setColor(QPalette.Disabled, role, QColor("#706781"))
        self.app.setPalette(palette)
        self.app.setQuitOnLastWindowClosed(False)
        self.home = config_dir or Path(os.getenv("LOCALAPPDATA") or Path.home()) / "Moru"
        self.config_file = self.home / "settings.json"
        self.home.mkdir(parents=True, exist_ok=True)
        self.cfg = self.load()
        i18n.use(self.cfg["language"])
        self.apply_ui_font()
        self.subscription = Subscription(self.home / "chatgpt.dpapi")
        self.chatgpt_history = []
        self.chatgpt_pending = None
        self.chatgpt_settings_refresh = None
        self.chatgpt_health = ""
        self.natural_settings_refresh = None
        self.docs = {}
        pack = model_pack(PROJECT)
        self.filename_embeddings = FilenameEmbeddings(pack) if pack else None
        self.current = None
        self.pending = None
        self.latest_command = None
        self.file_results = None
        self.initialized = False
        self.deferred = None
        self.demo_icons = demo_icons
        self.icon_provider = QFileIconProvider()
        self.graph = build_graph()
        self.jobs = Jobs()
        self.jobs.result.connect(self.on_job)
        self.jobs.progress.connect(self.on_progress)
        self.pet = Pet(self.cfg["size"], self.cfg["top"])
        self.pet.set_character(self.cfg["character"])
        self.tower = CatTower(self.pet.scale, self.cfg["top"])
        self.tower_trip = QVariantAnimation(self, duration=1840, startValue=0.0, endValue=1.0)
        self.tower_trip.valueChanged.connect(self.animate_tower_trip)
        self.tower_trip.finished.connect(self.finish_tower_trip)
        self.tower.bell.clicked.connect(self.ring_nap_bell)
        self.pet.tower_rest_changed.connect(self.tower_pose_changed)
        self.wheel = CatWheel(self.pet.scale, self.cfg["top"])
        self.hammock = CatHammock(self.pet.scale, self.cfg["top"])
        self.hammock.swayed.connect(self.follow_hammock)
        self.toy = CatTeaser(self.pet.scale, self.cfg["top"])
        self.tunnel = CatTunnel(self.pet.scale, self.cfg["top"])
        self.tunnel_trip = None
        self.tunnel_run = QVariantAnimation(self)
        self.tunnel_run.valueChanged.connect(self.animate_tunnel_trip)
        self.tunnel_run.finished.connect(self.finish_tunnel_trip)
        self.tunnel.tapped.connect(self.start_tunnel_trip)
        self.tunnel.drag_requested.connect(self.move_tunnel)
        self.tunnel.drag_finished.connect(lambda: self.remember_furniture_position(self.tunnel, "tunnel_position"))
        self.portal_trip = None
        self.last_portal_at = float("-inf")
        self.portal_run = QVariantAnimation(self, duration=2170, startValue=0, endValue=2170)
        self.portal_run.valueChanged.connect(self.animate_portal)
        self.portal_run.finished.connect(self.finish_portal)
        self.ball = CatBall(self.pet.scale, self.cfg["top"])
        self.ball_timer = QTimer(self, interval=16, timerType=Qt.PreciseTimer, timeout=self.roll_ball)
        self.ball_samples = deque(maxlen=8)
        self.ball_motion = None
        self.ball_swat_at = None
        self.ball.grabbed.connect(self.grab_ball)
        self.ball.drag_requested.connect(self.move_ball)
        self.ball.drag_finished.connect(self.release_ball)
        self.toy_follow = QTimer(self, interval=16, timerType=Qt.PreciseTimer, timeout=self.follow_toy)
        self.feather_pounce = None
        self.feather_attempt = None
        self.toy_drag_held = False
        self.prank_timer = QTimer(self, interval=PRANK_INTERVAL_MS, timeout=self.prank_icons)
        self.icon_trip_timer = QTimer(self, interval=16, timerType=Qt.PreciseTimer, timeout=self.animate_icon_trip)
        self.icon_trip = None
        self.layout_request = None
        self.prank_display = None
        self.organize_displays = deque()
        self.organize_had_icons = False
        self.organized_paths = set()
        self.toy.drag_requested.connect(self.move_toy)
        self.toy.drag_finished.connect(self.release_toy)
        for furniture, key in ((self.tower, "tower_position"), (self.wheel, "wheel_position"),
                               (self.hammock, "hammock_position")):
            furniture.drag_requested.connect(lambda position, cursor, item=furniture: self.move_furniture(item, position, cursor))
            furniture.drag_finished.connect(lambda item=furniture, name=key: self.remember_furniture_position(item, name))
        self.dog_props = {}
        for number in maltese.YARD:
            prop = maltese.DogFurniture(number, self.pet.scale, self.cfg["top"])
            prop.drag_requested.connect(lambda pos, cursor, item=prop: self.move_furniture(item, pos, cursor))
            prop.drag_finished.connect(lambda item=prop: self.remember_furniture_position(item, item.key))
            self.dog_props[number] = prop
        self.pet.drag_started.connect(lambda: self.leave_dog_yard(dragging=True))
        self.pet.leave_yard.connect(self.leave_dog_yard)
        self.pet.drag_started.connect(self.stop_wheel)
        self.pet.drag_started.connect(self.leave_hammock)
        self.pet.drag_started.connect(self.stop_toy_chase)
        self.pet.drag_started.connect(self.stop_ball_play)
        self.chat = Chat(self)
        self.refresh_chatgpt_hint()
        self.chat.submitted.connect(self.submit)
        self.pet.context.connect(self.open_menu)
        self.pet.tapped.connect(self.pet_tapped)
        self.pet.moved.connect(self.remember_position)
        self.pet.dropped.connect(self.drop)
        self.pet.files_dropped.connect(self.play_dropped_files)
        self.pet.interacted.connect(self.record_pet_activity)
        self.pet.interacted.connect(self.stop_tunnel_trip)
        self.pet.drag_started.connect(self.interrupt_icon_layout)
        self.pet.walk_finished.connect(self.choose_roaming_action)
        self.pet.auto_motion_finished.connect(self.resume_roaming)
        self.chat.finished.connect(self.record_pet_activity)
        self.speech = None
        self.focus_until = None
        self.focus_timer = QTimer(self, interval=250, timerType=Qt.PreciseTimer, timeout=self.focus_tick)
        self.music = Music(self)
        self.menu = self.build_menu()
        self.tray = QSystemTrayIcon(self.pet_icon(), self)
        self.tray.setToolTip(tr("모루 · 클릭하면 다시 표시"))
        self.tray_menu = QMenu(self.pet)
        self.tray_menu.addAction(tr("모루 다시 표시"), self.show_pet)
        self.tray_menu.addAction(tr("대화하기"), self.open_chat)
        self.tray_menu.addAction(tr("모루 숨기기"), self.hide_pet)
        self.tray_menu.addSeparator()
        self.tray_menu.addAction(tr("종료"), self.app.quit)
        self.tray.setContextMenu(self.tray_menu)
        self.tray.activated.connect(self.tray_activated)
        self.tray.show()
        self.download_tracker = None
        self.download_watch = QFileSystemWatcher(self)
        self.download_watch.directoryChanged.connect(lambda _path: self.download_check.start(220))
        self.download_check = QTimer(self, singleShot=True, timeout=self.scan_downloads)
        self.download_notice = None
        self.download_notice_timer = QTimer(self, singleShot=True, timeout=self.close_download_notice)
        self.notification_notice = None
        self.notification_current = None
        self.notification_queue = deque()
        self.notification_bridge = WindowsNotifications(self)
        self.notification_bridge.received.connect(self.app_notifications_received)
        self.alarm_timer = QTimer(self, interval=500, timeout=self.check_alarms)
        self.alarm_timer.start()
        self.reminder_timer = QTimer(self, interval=15000, timeout=self.check_reminders)
        self.reminder_timer.start()
        self.hotkey = ShowMoruHotkey(self.show_pet)
        self.has_hotkey = os.name == "nt" and bool(
            ctypes.windll.user32.RegisterHotKey(None, self.hotkey.ID, 0x4003, ord("M"))
        )
        if os.name == "nt":
            self.app.installNativeEventFilter(self.hotkey)
            self.app.aboutToQuit.connect(self.unregister_hotkeys)
        self.app.installEventFilter(self)
        self.random_timer = QTimer(self, singleShot=True, timerType=Qt.PreciseTimer, timeout=self.random_action)
        self.manual_walk = False
        self.last_random_action = None
        self.random_actions = []
        self.schedule_random()
        self.place()
        self.pet.show()
        self.refresh_speech()
        self.reindex()
        self.configure_downloads()
        self.notification_bridge.configure(self.cfg["notification_enabled"], self.cfg["notification_apps"])
        QTimer.singleShot(0, self.check_reminders)
        self.app.aboutToQuit.connect(self.stop_portal)
        self.app.aboutToQuit.connect(self.notification_bridge.stop)
        self.app.aboutToQuit.connect(self.jobs.close)

    def load(self):
        defaults = dict(language="ko", character="moru", music={}, size=3, top=True, volume=50, examples=False, random_actions=True, download_alerts=True,
                        chat_opacity=100, chat_width=CHAT_WIDTH, chat_height=CHAT_HEIGHT, chat_always_on_top=True,
                        file_search_order="name",
                        speak_rate=0, speak_style="natural", natural_voice_path="",
                        focus_seconds=1500, notification_enabled=False, notification_apps={},
                        notification_names={}, alarms={}, reminders={},
                        chatgpt_host="", chatgpt_models={},
                        speak=False, date="", snacks=0, plays=0, mood=70, fullness=70, hat=False, reward_day="",
                        shortcuts={}, diary="", remember=False, position=[], tower_position=[], wheel_position=[],
                        toy_position=[], ball_position=[], tunnel_position=[], hammock_position=[])
        defaults.update({f"{kind}_yard_{n}_position": [] for kind in maltese.YARD_KEYS.values() for n in maltese.YARD})
        try:
            data = json.loads(self.config_file.read_text(encoding="utf-8"))
            defaults.update({key: value for key, value in data.items()
                             if key in defaults and type(value) is type(defaults[key])})
            if ("reward_day" not in data and defaults["hat"]
                    and defaults["snacks"] >= 1 and defaults["plays"] >= 2):
                defaults["reward_day"] = defaults["date"]
            if "natural_voice_path" not in data and defaults["speak_style"] == "cute":
                defaults["speak_style"] = "natural"
        except (OSError, ValueError, AttributeError):
            pass
        if defaults["language"] not in i18n.LANGUAGES:
            defaults["language"] = "ko"
        if defaults["character"] not in ("moru", *maltese.NAMES):
            defaults["character"] = "moru"
        defaults["size"] = min(6, max(2, defaults["size"]))
        defaults["chat_opacity"] = min(100, max(CHAT_MIN_OPACITY, defaults["chat_opacity"]))
        defaults["chat_width"] = min(CHAT_MAX_SIZE.width(), max(CHAT_MIN_SIZE.width(), defaults["chat_width"]))
        defaults["chat_height"] = min(CHAT_MAX_SIZE.height(), max(CHAT_MIN_SIZE.height(), defaults["chat_height"]))
        if defaults["file_search_order"] not in FILE_SEARCH_ORDERS:
            defaults["file_search_order"] = "name"
        return defaults

    def save(self):
        temp = self.config_file.with_suffix(".tmp")
        try:
            persisted = self.cfg if self.cfg["remember"] else {**self.cfg, "diary": ""}
            temp.write_text(json.dumps(persisted, ensure_ascii=False, indent=2), encoding="utf-8")
            temp.replace(self.config_file)
        except OSError as exc:
            self.chat.card(tr("설정 저장 실패"), str(exc))

    def remember_position(self, point):
        if not self.furniture_in_use():
            self.cfg["position"] = [point.x(), point.y()]
            self.save()
            self.schedule_random()
        if self.chat.isVisible():
            self.position_chat()

    def place(self):
        screen = self.app.primaryScreen()
        box = screen.availableGeometry()
        point = box.bottomRight() - QPoint(self.pet.width() + 48, self.pet.height() + 38)
        if len(self.cfg["position"]) == 2 and all(isinstance(x, int) for x in self.cfg["position"]):
            saved = QPoint(*self.cfg["position"])
            saved_screen = self.app.screenAt(saved)
            if saved_screen is not None:
                point = saved
                screen = saved_screen
        self.keep_pet_on_screen(point, screen)

    def keep_pet_on_screen(self, point, screen):
        area = screen.availableGeometry()
        x = max(area.left(), min(point.x(), area.right() - self.pet.width() + 1))
        y = max(area.top(), min(point.y(), area.bottom() - self.pet.height() + 1))
        self.pet.move(x, y)

    def pet_icon(self):
        from PySide6.QtGui import QPixmap
        pixmap = QPixmap(self.pet.size())
        pixmap.fill(Qt.transparent)
        painter = QPainter(pixmap)
        self.pet.draw(painter)
        painter.end()
        return QIcon(pixmap)

    def build_menu(self):
        menu = QMenu(self.pet)
        menu.setObjectName("petMenu")
        menu.addAction(tr("대화하기"), self.open_chat)
        menu.addAction(tr("화면 캡처"), self.open_screen_capture)
        menu.addAction(tr("작업 관리자"), self.open_task_manager)
        menu.addAction(tr("일정 관리"), self.manage_reminders)
        playground = QMenu(tr("놀이터"), menu)
        menu.addMenu(playground)
        self.tower_action = playground.addAction(tr("캣타워"))
        self.tower_action.setCheckable(True)
        self.tower_action.toggled.connect(self.toggle_tower)
        self.hammock_action = playground.addAction(tr("흔들 해먹"))
        self.hammock_action.setCheckable(True)
        self.hammock_action.toggled.connect(self.toggle_hammock)
        self.wheel_action = playground.addAction(tr("캣휠"))
        self.wheel_action.setCheckable(True)
        self.wheel_action.toggled.connect(self.toggle_wheel)
        self.toy_action = playground.addAction(tr("깃털 장난감"))
        self.toy_action.setCheckable(True)
        self.toy_action.toggled.connect(self.toggle_toy)
        self.ball_action = playground.addAction(tr("공 장난감"))
        self.ball_action.setCheckable(True)
        self.ball_action.toggled.connect(self.toggle_ball)
        self.tunnel_action = playground.addAction(tr("터널 놀이"))
        self.tunnel_action.setCheckable(True)
        self.tunnel_action.toggled.connect(self.toggle_tunnel)
        self.cat_yard = playground.actions()
        self.dog_yard = {}
        for number in maltese.YARD:
            choice = playground.addAction(maltese.CLIPS[number]["title"])
            choice.setCheckable(True)
            choice.toggled.connect(lambda checked, n=number: self.toggle_dog_prop(n, checked))
            self.dog_yard[number] = choice
        self.music.menu(menu)
        self.prank_action = menu.addAction(tr("장난꾸러기 모드"))
        self.prank_action.setCheckable(True)
        self.prank_action.toggled.connect(self.toggle_prank)
        self.organize_action = menu.addAction(tr("정리하기"))
        self.organize_action.setCheckable(True)
        self.organize_action.toggled.connect(self.toggle_organize)
        menu.addAction(tr("설정"), self.settings)
        actions = QMenu(tr("행동"), menu)
        menu.addMenu(actions)
        actions.addAction(tr("랜덤 이동"), self.start_manual_walk)
        actions.addAction(tr("포탈 링"), self.start_manual_portal)
        actions.addSeparator()
        self.motion_items = []
        self.motion_groups = []
        for start in range(0, len(ACTIONS), 5):
            stop = min(start + 5, len(ACTIONS))
            group = QMenu(f"{ACTIONS[start]} · {ACTIONS[stop - 1]}", actions)
            actions.addMenu(group)
            self.motion_groups.append((group, start, stop))
            for index in range(start, stop):
                action = index + 1
                item = group.addAction(ACTIONS[index])
                self.motion_items.append(item)
                item.triggered.connect(lambda checked=False, action=action: self.perform((action,)))
        self.update_yard_menu()
        self.focus_action = menu.addAction(tr("집중 타이머"), self.focus)
        if self.demo_icons:
            menu.addAction(tr("데모 아이콘으로 장난"), self.demo)
        menu.addSeparator()
        menu.addAction(tr("모루 숨기기"), self.hide_pet)
        menu.addAction(tr("종료"), self.app.quit)
        return menu

    def update_yard_menu(self):
        character = self.pet.character
        is_dog = character in maltese.NAMES
        titles = [maltese.clips(character)[i]["title"] for i in range(1, 71)] if is_dog else ACTIONS
        for item, title in zip(self.motion_items, titles):
            item.setText(tr(title))
        for group, start, stop in self.motion_groups:
            group.setTitle(f"{tr(titles[start])} · {tr(titles[stop - 1])}")
        for option in self.cat_yard:
            option.setVisible(not is_dog)
        for number, option in self.dog_yard.items():
            option.setVisible(is_dog)
            if is_dog:
                self.dog_props[number].set_character(character)
                option.setText(tr(self.dog_props[number].TITLE))

    def toggle_dog_prop(self, number, shown):
        prop = self.dog_props[number]
        if shown:
            self.show_furniture(prop, prop.key)
        else:
            if self.pet.yard == number:
                self.leave_dog_yard()
            prop.hide()

    def enter_dog_yard(self, prop):
        self.music.finish()
        self.prepare_manual_movement()
        self.jobs.cancel("delivery")
        # Occupied sheets include the prop, including the parts in front of the pup.
        prop.hide()
        self.pet.landing_tick = None
        self.pet.yard = prop.number
        self.pet.waking = False
        self.pet.frame = self.pet.subframe = 0
        self.pet.setToolTip(tr("클릭하면 일어나요 · 드래그하면 내려와요") if prop.number in maltese.rests(self.pet.character)
                            else tr("클릭하면 다시 놀아요 · 드래그하면 내려와요"))
        self.align_pet_to_furniture(prop)
        self.pet.update()
        self.schedule_random()

    def leave_dog_yard(self, *, dragging=False):
        if not self.pet.yard:
            return
        prop = self.dog_props[self.pet.yard]
        self.pet.yard = 0
        self.pet.waking = False
        self.pet.frame = self.pet.subframe = 0
        self.pet.setToolTip(tr(maltese.NAMES[self.pet.character]) + " · " + tr("우클릭 메뉴"))
        if self.dog_yard[prop.number].isChecked() and self.pet.isVisible():
            prop.show()
            if not dragging:
                area = prop.screen().availableGeometry()
                gap = 4 * self.pet.scale
                target = prop.x() - self.pet.width() - gap
                if target < area.left():
                    target = prop.geometry().right() + gap
                self.keep_pet_on_screen(QPoint(target, prop.y()), prop.screen())
            self.pet.raise_()
        self.pet.update()
        self.schedule_random()

    def pet_tapped(self):
        if not self.pet.yard:
            self.music.tap()
        elif not self.pet.waking:
            if self.pet.yard in maltese.rests(self.pet.character):
                self.pet.waking = True
                end = maltese.rests(self.pet.character)[self.pet.yard][1]
                self.pet.frame = end * maltese.clips(self.pet.character)[self.pet.yard]["ms"] // 64
            else:
                self.pet.frame = 0
            self.pet.subframe = 0
            self.pet.update()

    def change_character(self, character):
        if character == self.pet.character:
            return
        self.music.finish()
        self.music.cache.clear()
        self.stop_tunnel_trip()
        self.stop_portal()
        self.tower_trip.stop()
        for option in (*self.cat_yard, *self.dog_yard.values()):
            option.setChecked(False)
        self.pet.stop_roaming()
        self.pet.clear_icon()
        self.pet.set_character(character)
        self.cfg["character"] = character
        self.update_yard_menu()
        self.tray.setIcon(self.pet_icon())
        self.schedule_random()

    def open_menu(self, point):
        self.menu.popup(point)

    def toggle_prank(self, enabled):
        if enabled:
            self.organize_action.setChecked(False)
            if self.focus_until:
                self.prank_action.setChecked(False)
                self.queue_notification(tr("장난꾸러기 모드"), tr("집중 타이머가 끝난 뒤 장난꾸러기 모드를 다시 켜 주세요."))
                return
            self.prepare_manual_movement(for_layout=True)
            self.prank_display = self.capture_icon_display(self.prank_action)
            if self.prank_display is None:
                return
            self.prank_timer.start()
            QTimer.singleShot(0, self.prank_icons)
        else:
            self.prank_display = None
            self.prank_timer.stop()
            if self.layout_request == "prank":
                self.jobs.cancel("desktop-layout")
            self.stop_icon_trip()

    def prank_icons(self):
        display = self.prank_display
        if (display and self.prank_action.isChecked() and self.pet.isVisible() and not self.focus_until
                and self.pet.origin is None and not self.pet.ghost and not self.pet.action
                and self.pet.stage == "idle" and not self.furniture_in_use()
                and not self.toy_follow.isActive() and not self.ball_timer.isActive() and self.icon_trip is None
                and self.tunnel_trip is None and self.portal_trip is None and not self.manual_walk
                and self.pet.windowHandle().screen().name() == display.qt_name):
            self.request_icon_layout("prank", display)

    def toggle_organize(self, enabled):
        if not enabled:
            self.organize_displays.clear()
            if self.layout_request == "organize":
                self.jobs.cancel("desktop-layout")
            self.stop_icon_trip()
            return
        self.prank_action.setChecked(False)
        self.prepare_manual_movement(for_layout=True)
        display = self.capture_icon_display(self.organize_action)
        if display is None:
            return
        self.organize_displays = deque(self.connected_icon_displays(display))
        self.organize_had_icons = False
        self.organized_paths.clear()
        self.continue_organizing()

    def continue_organizing(self):
        if not self.organize_action.isChecked() or self.icon_trip is not None:
            return
        if self.organize_displays:
            self.request_icon_layout("organize", self.organize_displays[0])
        else:
            self.finish_organizing()

    def finish_organizing(self):
        self.organize_action.setChecked(False)
        count = len(self.organized_paths)
        if count:
            self.pet.play((30,))
        if count:
            message = tr("바탕화면 아이콘 {n}개를 정리했어요.").format(n=count)
        elif self.organize_had_icons:
            message = tr("파일과 폴더 아이콘이 이미 정리돼 있어요.")
        else:
            message = tr("연결된 화면에 정리할 파일이나 폴더 아이콘이 없어요.")
        if count:
            self.tray.showMessage(tr("모루 · 정리하기"), message)
        else:
            self.queue_notification(tr("정리하기"), message)

    def interrupt_icon_layout(self):
        self.organize_action.setChecked(False)
        self.stop_icon_trip()

    def capture_icon_display(self, action):
        try:
            device = desktop_monitor_device(int(self.pet.winId()))
        except DesktopLayoutError as error:
            action.setChecked(False)
            self.queue_notification(action.text(), tr(str(error)))
            return None
        return IconDisplay(device, self.pet.windowHandle().screen().name())

    def connected_icon_displays(self, current):
        yield current
        devices = {current.device.casefold()}
        for screen in self.app.screens():
            if screen.name() == current.qt_name:
                continue
            # Resolve through a native window so Qt names and mixed DPI coordinates are not guessed.
            window = QWindow(screen)
            window.setFlags(Qt.Tool | Qt.FramelessWindowHint)
            window.setGeometry(QRect(screen.geometry().center(), QSize(1, 1)))
            try:
                device = desktop_monitor_device(int(window.winId()))
            except DesktopLayoutError:
                continue
            finally:
                window.destroy()
            if device.casefold() not in devices:
                devices.add(device.casefold())
                yield IconDisplay(device, screen.name())

    def request_icon_layout(self, operation, display):
        if "desktop-layout" in self.jobs.active:
            return
        self.layout_request = operation
        self.jobs.start(
            "desktop-layout",
            lambda cancel: (operation, display, plan_desktop_move(display.device, operation == "organize", cancel)),
        )

    def show_icon_layout(self, value, error):
        if error:
            if self.layout_request == "prank":
                self.prank_action.setChecked(False)
            else:
                self.organize_action.setChecked(False)
            if not isinstance(error, Cancelled):
                message = tr(str(error)) if isinstance(error, DesktopLayoutError) else tr("Windows 바탕화면에 연결할 수 없어요.")
                self.queue_notification(tr("바탕화면 배치"), message)
            return
        operation, display, (move, origin, has_icons) = value
        screen = next((screen for screen in self.app.screens() if screen.name() == display.qt_name), None)
        if operation == "organize":
            if not self.organize_action.isChecked() or not self.organize_displays or self.organize_displays[0] != display:
                return
            self.organize_had_icons |= has_icons
            if move is None or screen is None:
                self.organize_displays.popleft()
                self.continue_organizing()
                return
        can_prank = self.prank_action.isChecked() and not self.focus_until and self.prank_display == display
        if operation == "prank" and can_prank and not move:
            self.prank_action.setChecked(False)
            message = (tr("이 화면에 아이콘을 놓을 빈칸이 없어요.") if has_icons else
                       tr("이 화면에 옮길 파일이나 폴더가 없어요. 아이콘이 있는 화면으로 모루를 옮긴 뒤 다시 켜 주세요."))
            self.queue_notification(tr("장난꾸러기 모드"), message)
            return
        if (move and screen and (operation == "organize" or can_prank)
                and self.pet.isVisible() and self.pet.origin is None and not self.furniture_in_use()
                and not self.toy_follow.isActive() and not self.ball_timer.isActive()
                and self.tunnel_trip is None and self.portal_trip is None and not self.manual_walk
                and (operation == "organize" or self.pet.windowHandle().screen() == screen)):
            self.stop_icon_trip()
            self.start_icon_trip(move, display.device, screen, origin, operation == "prank")
        elif operation == "organize":
            self.organize_action.setChecked(False)

    def start_icon_trip(self, move, device, screen, origin, prank):
        self.record_pet_activity()
        self.pet.play(())
        self.pet.set_stage("idle")
        self.pet.landing_tick = None
        corner, ratio = screen.geometry().topLeft(), screen.devicePixelRatio()
        source, target = (
            corner + QPoint(round((x - origin[0]) / ratio) + 16, round((y - origin[1]) / ratio) + 16)
            for x, y in (move.before, move.after)
        )
        start = self.pet.pos()
        offset = QPoint(self.pet.width() // 2, self.pet.height() // 2)
        pick_up = source - offset
        put_down = target - offset
        ghost = IconGhost(self.icon_provider.icon(QFileInfo(str(move.path))), move.path.name, QRect(source, source))
        ghost.hide()
        cross_screen = self.pet.windowHandle().screen() != screen
        self.icon_trip = IconTrip(ghost, move, device, screen, start, pick_up, put_down, target, time.monotonic(), prank, cross_screen)
        self.icon_trip_timer.start()

    def animate_icon_trip(self):
        trip = self.icon_trip
        elapsed = time.monotonic() - trip.started
        approach_delta = trip.pickup - trip.start
        carry_delta = trip.drop - trip.pickup
        approach_speed, carry_speed = (470, 330) if trip.prank else (450, 340)
        approach = max(.35, hypot(approach_delta.x(), approach_delta.y()) / approach_speed)
        carry = max(.5, hypot(carry_delta.x(), carry_delta.y()) / carry_speed)
        pick_time, drop_time = .34, .42
        if elapsed < approach:
            self.walk_icon_trip(trip, trip.start, trip.pickup, elapsed / approach, "walk", constrain=not trip.cross_screen)
            return
        elapsed -= approach
        if elapsed < pick_time:
            self.keep_pet_on_screen(trip.pickup, trip.screen)
            self.pose_icon_trip(trip, "pick", 31)
            return
        elapsed -= pick_time
        if elapsed < carry:
            self.walk_icon_trip(trip, trip.pickup, trip.drop, elapsed / carry, "carry")
            trip.ghost.move(self.pet.geometry().center() - QPoint(37, 42))
            trip.ghost.show()
            return
        elapsed -= carry
        if elapsed < drop_time:
            self.keep_pet_on_screen(trip.drop, trip.screen)
            self.pose_icon_trip(trip, "drop", 35)
            hand = self.pet.geometry().center() - QPoint(37, 42)
            delta = trip.destination - QPoint(37, 29) - hand
            trip.ghost.move(hand + QPoint(round(delta.x() * elapsed / drop_time), round(delta.y() * elapsed / drop_time)))
            trip.ghost.show()
            return
        self.keep_pet_on_screen(trip.drop, trip.screen)
        trip.ghost.move(trip.destination - QPoint(37, 29))
        self.icon_trip_timer.stop()
        self.jobs.start("desktop-drop", lambda cancel: place_desktop_icon(trip.device, trip.move, cancel))

    def walk_icon_trip(self, trip, from_point, to_point, fraction, motion, *, constrain=True):
        delta = to_point - from_point
        if delta.x():
            self.pet.direction = 1 if delta.x() > 0 else -1
        self.pet.icon_moving = motion
        point = from_point + QPoint(round(delta.x() * fraction), round(delta.y() * fraction))
        if constrain:
            self.keep_pet_on_screen(point, trip.screen)
        else:
            self.pet.move(point)
        self.pet.update()

    def pose_icon_trip(self, trip, phase, action):
        if trip.phase != phase:
            trip.phase = phase
            self.pet.icon_moving = ""
            self.pet.play((action,))

    def close_icon_ghost(self):
        if self.icon_trip:
            self.icon_trip.ghost.close()
            self.icon_trip.ghost.deleteLater()
            self.icon_trip = None

    def stop_icon_trip(self):
        self.jobs.cancel("desktop-drop")
        self.icon_trip_timer.stop()
        self.close_icon_ghost()
        self.pet.icon_moving = ""
        self.pet.update()

    def finish_icon_drop(self, moved, error):
        trip = self.icon_trip
        self.stop_icon_trip()
        if trip is None:
            return
        if error and not isinstance(error, Cancelled):
            action = self.prank_action if trip.prank else self.organize_action
            action.setChecked(False)
            message = tr(str(error)) if isinstance(error, DesktopLayoutError) else tr("바탕화면 아이콘을 내려놓을 수 없어요.")
            self.queue_notification(action.text(), message)
        elif not moved and not isinstance(error, Cancelled):
            action = self.prank_action if trip.prank else self.organize_action
            action.setChecked(False)
            self.queue_notification(action.text(), tr("아이콘 위치를 바꾸지 못했어요. 바탕화면에서 아이콘을 직접 옮길 수 있는지 확인한 뒤 다시 켜 주세요."))
        elif trip.prank:
            if moved:
                self.pet.play((11,))
        elif moved:
            self.organized_paths.add(trip.move.path)
            QTimer.singleShot(180, self.continue_organizing)


    def position_furniture(self, furniture, position=None, screen=None):
        anchor = self.pet.geometry().center() if position is None else position
        screen = screen or self.app.screenAt(anchor) or self.app.primaryScreen()
        area = screen.availableGeometry()
        if position is None:
            gap = self.pet.scale * 5
            x = self.pet.geometry().right() + gap
            if x + furniture.width() > area.right():
                x = self.pet.x() - gap - furniture.width()
            y = max(self.pet.geometry().bottom(), area.bottom() - 16) - furniture.height()
            if isinstance(furniture, maltese.DogFurniture):
                occupied = [p.geometry() for p in self.dog_props.values()
                            if p is not furniture and self.dog_yard[p.number].isChecked()]
                occupied.append(self.pet.geometry())
                # Search the rows beside the pet, then the rows above and below.
                step = furniture.width() + gap
                for row in range(1 + area.height() // furniture.height()):
                    for sign in (1, -1):
                        cy = self.pet.y() + sign * row * (furniture.height() + gap)
                        for col in range(1, 2 + area.width() // step):
                            for side in (1, -1):
                                rect = QRect(self.pet.x() + side * col * step, cy,
                                             furniture.width(), furniture.height())
                                if area.contains(rect) and not any(r.intersects(rect) for r in occupied):
                                    furniture.move(rect.topLeft())
                                    return
            for other in (self.tower, self.wheel, self.hammock):
                if (other is not furniture and other.isVisible()
                        and other.geometry().intersects(QRect(x, y, furniture.width(), furniture.height()))):
                    x = other.x() - gap - furniture.width() if x >= self.pet.x() else other.geometry().right() + gap
            position = QPoint(x, y)
        x = max(area.left(), min(position.x(), area.right() - furniture.width() + 1))
        bottom = area.bottom() - furniture.height() + 1
        clearance = max(0, 40 - furniture.SEAT_Y) * self.pet.scale
        top = min(bottom, area.top() + clearance)
        y = max(area.top(), top, min(position.y(), bottom))
        furniture.move(x, y)

    def show_furniture(self, furniture, key):
        saved = self.cfg[key]
        position = None
        if len(saved) == 2 and all(type(value) is int for value in saved):
            candidate = QPoint(*saved)
            if self.app.screenAt(candidate):
                position = candidate
        if isinstance(furniture, maltese.DogFurniture) and position is not None:
            if self.pet.geometry().intersects(QRect(position, furniture.size())):
                position = None
        self.position_furniture(furniture, position)
        furniture.show()
        self.pet.raise_()

    def move_furniture(self, furniture, position, cursor):
        self.position_furniture(furniture, position, self.app.screenAt(cursor))
        if self.furniture_in_use() is furniture:
            self.align_pet_to_furniture(furniture)
            if self.chat.isVisible():
                self.position_chat()

    def remember_furniture_position(self, furniture, key):
        self.cfg[key] = [furniture.x(), furniture.y()]
        self.save()

    def toggle_tower(self, shown):
        self.record_pet_activity()
        if shown:
            self.show_furniture(self.tower, "tower_position")
        else:
            self.tower.hide()
            if self.pet.tower_rest:
                self.pet.set_tower_rest(False)
                self.place()
                if self.chat.isVisible():
                    self.position_chat()
                self.schedule_random()

    def tower_pose_changed(self, pose):
        self.tower.set_bell(pose)
        if pose not in ("wake", "dismount"):
            self.tower_trip.stop()

    def ring_nap_bell(self):
        if self.pet.tower_rest != "sleep" or not self.tower.isVisible() or not self.pet.isVisible():
            return
        self.record_pet_activity()
        self.pet.clear_icon()
        self.pet.play(())
        self.pet.set_stage("idle")
        self.pet.tower_wake_progress = 0.0
        self.pet.set_tower_pose("wake")
        self.tower_trip.start()

    def animate_tower_trip(self, elapsed):
        if self.pet.tower_rest not in ("wake", "dismount"):
            return
        if elapsed < TOWER_WAKE_PART:
            self.pet.tower_wake_progress = elapsed / TOWER_WAKE_PART
            self.pet.update()
            return
        self.pet.tower_wake_progress = (elapsed - TOWER_WAKE_PART) / (1.0 - TOWER_WAKE_PART)
        self.pet.set_tower_pose("dismount")
        self.align_pet_to_furniture(self.tower)
        if self.chat.isVisible():
            self.position_chat()
        self.pet.update()

    def finish_tower_trip(self):
        if self.pet.tower_rest != "dismount":
            return
        self.pet.landing_tick = LANDING_CONTACT_FRAME * LANDING_TICKS_PER_FRAME
        self.pet.landing_sway = 0.0
        self.pet.set_tower_rest(False)
        self.remember_position(self.pet.pos())

    def toggle_wheel(self, shown):
        self.record_pet_activity()
        if shown:
            self.show_furniture(self.wheel, "wheel_position")
        else:
            self.wheel.hide()
            if self.pet.wheel_running:
                self.stop_wheel()
                self.place()
                if self.chat.isVisible():
                    self.position_chat()
                self.schedule_random()

    def stop_wheel(self):
        if self.pet.wheel_running:
            self.pet.wheel_running = False
            self.wheel.set_running(False)
            self.pet.update()

    def toggle_hammock(self, shown):
        self.record_pet_activity()
        if shown:
            self.show_furniture(self.hammock, "hammock_position")
        else:
            if self.pet.hammock_rest:
                self.leave_hammock()
                self.place()
                if self.chat.isVisible():
                    self.position_chat()
            self.hammock.hide()

    def follow_hammock(self, angle):
        if not self.pet.hammock_rest:
            return
        self.pet.hammock_angle = angle
        self.pet.move(self.hammock.perch() - QPoint(self.pet.width() // 2, HAMMOCK_SEAT * self.pet.scale))
        self.pet.update()
        if self.chat.isVisible():
            self.position_chat()

    def leave_hammock(self):
        if self.pet.hammock_rest:
            self.pet.hammock_rest = False
            self.pet.hammock_angle = 0.0
            self.pet.update()
            self.schedule_random()

    def position_tunnel(self, position=None, screen=None):
        pet = self.pet.geometry()
        anchor = pet.center() if position is None else position
        screen = screen or self.app.screenAt(anchor) or self.app.primaryScreen()
        area = screen.availableGeometry()
        tunnel = self.tunnel
        tunnel.fit(self.pet.scale, area.width())
        margin = min(pet.width(), max(0, (area.width() - tunnel.width()) // 2))
        if position is None:
            x = pet.right() + 5 * self.pet.scale
            if x + tunnel.width() + margin > area.right() + 1:
                x = pet.left() - 5 * self.pet.scale - tunnel.width()
            position = QPoint(x, pet.bottom() - tunnel.SEAT_Y * tunnel.scale)
        left, right = area.left() + margin, area.right() + 1 - tunnel.width() - margin
        bottom = area.bottom() + 1 - tunnel.height()
        top = min(bottom, area.top() + max(0, 40 * self.pet.scale - tunnel.SEAT_Y * tunnel.scale))
        tunnel.move(max(left, min(position.x(), right)), max(top, min(position.y(), bottom)))

    def show_tunnel(self):
        screen = self.app.screenAt(self.pet.geometry().center()) or self.app.primaryScreen()
        saved = self.cfg["tunnel_position"]
        position = QPoint(*saved) if len(saved) == 2 and all(type(value) is int for value in saved) else None
        if position is not None and self.app.screenAt(position) != screen:
            position = None
        self.position_tunnel(position, screen)
        self.tunnel.show()
        self.pet.raise_()

    def toggle_tunnel(self, shown):
        if shown:
            self.show_pet()
            if not self.tunnel.isVisible():
                self.show_tunnel()
            self.start_tunnel_trip()
        else:
            self.stop_tunnel_trip()
            self.tunnel.hide()

    def move_tunnel(self, position, cursor):
        self.stop_tunnel_trip()
        self.position_tunnel(position, self.app.screenAt(cursor))

    def tunnel_point(self, side, offset=0):
        return self.tunnel.mouth(side) + QPoint(round(offset * self.pet.scale), -40 * self.pet.scale)

    def start_tunnel_trip(self):
        if self.tunnel_trip is not None or not self.tunnel.isVisible() or not self.pet.isVisible():
            return
        self.stop_toy_chase()
        self.stop_ball_play()
        self.interrupt_icon_layout()
        self.stop_wheel()
        self.leave_hammock()
        self.pet.set_tower_rest(False)
        self.jobs.cancel("icon")
        self.jobs.cancel("delivery")
        self.pet.clear_icon()
        self.pet.play(())
        self.pet.set_stage("idle")
        self.pet.landing_tick = None
        origin = self.pet.pos()
        direction = 1 if self.pet.geometry().center().x() <= self.tunnel.geometry().center().x() else -1
        entrance = self.tunnel_point(-direction, -38 if direction > 0 else -6)
        if self.app.screenAt(self.pet.geometry().center()) != self.app.screenAt(self.tunnel.geometry().center()):
            # Start outside the tunnel on its monitor when replayed after a cross-monitor drag.
            origin = entrance + QPoint(-direction * 12 * self.pet.scale, 0)
            self.pet.move(origin)
        distance = hypot(entrance.x() - origin.x(), entrance.y() - origin.y())
        approach_ms = max(250, min(2000, round(1000 * distance / (68 * self.pet.scale))))
        self.tunnel_trip = TunnelTrip(origin, direction, approach_ms)
        self.record_pet_activity()
        self.pet.raise_()
        self.tunnel_run.setStartValue(0)
        self.tunnel_run.setEndValue(approach_ms + TUNNEL_EXIT_END)
        self.tunnel_run.setDuration(approach_ms + TUNNEL_EXIT_END)
        self.tunnel_run.start()

    def animate_tunnel_trip(self, total_elapsed):
        trip = self.tunnel_trip
        if trip is None:
            return
        direction = trip.direction
        elapsed = total_elapsed - trip.approach_ms
        entrance = self.tunnel_point(-direction, -38 if direction > 0 else -6)
        covered = self.tunnel_point(-direction, 0 if direction > 0 else -44)
        exit_hidden = self.tunnel_point(direction, -44 if direction > 0 else 0)
        face = exit_hidden + QPoint(22 * direction * self.pet.scale, 0)
        outside = exit_hidden + QPoint(49 * direction * self.pet.scale, 0)
        self.pet.direction = direction
        mouth_x = self.tunnel.mouth(-direction if elapsed < TUNNEL_ENTER_END else direction).x()
        ripple = None

        def between(start, end, progress):
            return start + (end - start) * progress

        if elapsed < 0:
            motion = "approach"
            progress = total_elapsed / trip.approach_ms
            self.pet.direction = 1 if entrance.x() >= trip.origin.x() else -1
            point = between(trip.origin, entrance, progress)
        elif elapsed < TUNNEL_SNIFF_END:
            motion, progress, point = "sniff", elapsed / TUNNEL_SNIFF_END, entrance
        elif elapsed < TUNNEL_ENTER_END:
            motion = "enter"
            progress = (elapsed - TUNNEL_SNIFF_END) / (TUNNEL_ENTER_END - TUNNEL_SNIFF_END)
            point = between(entrance, covered, progress)
        elif elapsed < TUNNEL_INSIDE_END:
            motion, point = "inside", covered
            progress = (elapsed - TUNNEL_ENTER_END) / (TUNNEL_INSIDE_END - TUNNEL_ENTER_END)
            ripple = round((progress if direction > 0 else 1 - progress) * 62)
        elif elapsed < TUNNEL_PEEK_END:
            motion = "peek"
            progress = (elapsed - TUNNEL_INSIDE_END) / (TUNNEL_PEEK_END - TUNNEL_INSIDE_END)
            reach = min(1.0, progress / .44)
            point = between(exit_hidden, face, reach * (2 - reach))
        else:
            motion = "exit"
            progress = min(1.0, (elapsed - TUNNEL_PEEK_END) / (TUNNEL_EXIT_END - TUNNEL_PEEK_END))
            point = between(face, outside, progress)
        screen = self.app.screenAt(self.tunnel.geometry().center()) or self.app.primaryScreen()
        self.keep_pet_on_screen(point, screen)
        self.pet.show_tunnel_motion(motion, progress, mouth_x)
        self.tunnel.set_ripple(ripple)

    def stop_tunnel_trip(self, *, settle=True):
        trip = self.tunnel_trip
        if trip is None:
            return
        self.tunnel_trip = None
        self.tunnel_run.stop()
        motion = self.pet.tunnel_motion
        if settle and motion in ("enter", "inside", "peek", "exit"):
            side = trip.direction if motion in ("peek", "exit") else -trip.direction
            point = self.tunnel_point(side, 5 if side > 0 else -49)
            screen = self.app.screenAt(self.tunnel.geometry().center()) or self.app.primaryScreen()
            self.keep_pet_on_screen(point, screen)
        self.pet.show_tunnel_motion("")
        self.tunnel.set_ripple(None)
        self.schedule_random()

    def finish_tunnel_trip(self):
        self.stop_tunnel_trip(settle=False)
        self.remember_position(self.pet.pos())

    def toggle_toy(self, shown):
        if shown:
            self.record_pet_activity()
            self.show_furniture(self.toy, "toy_position")
        else:
            self.stop_toy_chase()
            self.toy.hide()

    def move_toy(self, position, cursor):
        self.position_furniture(self.toy, position, self.app.screenAt(cursor))
        if not self.toy_follow.isActive() or not self.toy_drag_held:
            self.stop_tunnel_trip()
            self.stop_ball_play()
            self.stop_toy_chase()
            self.interrupt_icon_layout()
            self.stop_wheel()
            self.leave_hammock()
            self.pet.set_tower_rest(False)
            self.jobs.cancel("icon")
            self.jobs.cancel("delivery")
            self.pet.clear_icon()
            self.pet.play(())
            self.pet.set_stage("idle")
            self.pet.landing_tick = None
            self.toy_follow.start()
            self.record_pet_activity()
        self.toy_drag_held = True

    def follow_toy(self):
        lure = self.toy.lure()
        if self.feather_pounce and self.advance_feather_pounce(lure):
            return
        delta = lure - self.pet.geometry().center()
        distance = hypot(delta.x(), delta.y())
        scale = self.pet.scale
        if self.feather_attempt is not None and (lure - self.feather_attempt).manhattanLength() >= 24 * scale:
            self.feather_attempt = None
        if distance <= 20 * scale and self.feather_attempt is None:
            now = time.monotonic()
            position = self.pet.pos()
            self.feather_pounce = FeatherPounce("windup", now, position, position)
            self.pet.toy_moving = False
            self.pet.show_feather_pose("windup")
            return
        gap = self.pet.scale * 14
        if distance <= gap + 1:
            self.pet.toy_moving = False
            self.pet.update()
            return
        self.follow_play_target(lure, delta, distance, gap)

    def follow_play_target(self, target, delta, distance, gap):
        if abs(delta.x()) > self.pet.scale:
            self.pet.direction = 1 if delta.x() > 0 else -1
        fraction = min((distance - gap) * .22, self.pet.scale * 2.4) / distance
        next_position = self.pet.pos() + QPoint(round(delta.x() * fraction), round(delta.y() * fraction))
        target_screen = self.app.screenAt(target)
        screen = self.app.screenAt(self.pet.geometry().center()) or target_screen or self.app.primaryScreen()
        bounds = screen.availableGeometry()
        if target_screen is None or target_screen == screen:
            next_position.setX(max(bounds.left(), min(next_position.x(), bounds.right() - self.pet.width() + 1)))
            next_position.setY(max(bounds.top(), min(next_position.y(), bounds.bottom() - self.pet.height() + 1)))
        self.pet.toy_moving = next_position != self.pet.pos()
        self.pet.move(next_position)
        self.pet.update()
        if self.chat.isVisible():
            self.position_chat()

    def advance_feather_pounce(self, lure):
        move = self.feather_pounce
        now = time.monotonic()
        elapsed = now - move.started
        scale = self.pet.scale
        if move.phase == "windup":
            delta = lure - self.pet.geometry().center()
            if hypot(delta.x(), delta.y()) > 27 * scale:
                self.feather_pounce = None
                self.pet.show_feather_pose("")
                return False
            if abs(delta.x()) > scale:
                self.pet.direction = 1 if delta.x() > 0 else -1
            if elapsed < .46:
                self.pet.show_feather_pose("windup", elapsed / .46)
                return True
            move.phase, move.started = "pounce", now
            move.landing = lure - self.pet.feather_contact()
            self.pet.show_feather_pose("pounce")
            return True
        if move.phase == "pounce":
            progress = min(1, elapsed / .33)
            delta = move.landing - move.launch
            point = move.launch + QPoint(round(delta.x() * progress),
                                         round(delta.y() * progress - sin(pi * progress) * 8 * scale))
            screen = self.app.screenAt(point + self.pet.rect().center()) or self.app.primaryScreen()
            self.keep_pet_on_screen(point, screen)
            self.pet.show_feather_pose("pounce", progress)
            if progress < 1:
                return True
            self.feather_attempt = lure
            if (self.pet.pos() + self.pet.feather_contact() - lure).manhattanLength() > 5 * scale:
                self.feather_pounce = None
                self.pet.show_feather_pose("")
                return False
            move.phase, move.started = "catch", now
            self.toy.set_caught(True)
            self.pet.show_feather_pose("catch")
            return True
        if move.phase == "catch":
            if elapsed < .28 and (lure - self.feather_attempt).manhattanLength() < 8 * scale:
                self.pet.show_feather_pose("catch", elapsed / .28)
                return True
            self.toy.set_caught(False)
            move.phase, move.started = "proud", now
            self.pet.show_feather_pose("proud")
            return True
        if elapsed < .75:
            self.pet.show_feather_pose("proud", elapsed / .75)
            return True
        self.feather_pounce = None
        self.pet.show_feather_pose("")
        if not self.toy_drag_held:
            self.stop_toy_chase()
            return True
        return False

    def stop_toy_chase(self):
        self.toy_drag_held = False
        if self.toy_follow.isActive():
            self.toy_follow.stop()
            self.feather_pounce = None
            self.feather_attempt = None
            self.toy.set_caught(False)
            self.pet.toy_moving = False
            self.pet.show_feather_pose("")
            self.schedule_random()

    def release_toy(self):
        self.toy_drag_held = False
        if self.feather_pounce is None or self.feather_pounce.phase not in ("catch", "proud"):
            self.stop_toy_chase()
        self.remember_furniture_position(self.toy, "toy_position")

    def toggle_ball(self, shown):
        if shown:
            self.record_pet_activity()
            self.show_furniture(self.ball, "ball_position")
        else:
            self.stop_ball_play()
            self.ball.hide()

    def grab_ball(self):
        self.stop_ball_play()
        self.ball_samples.clear()
        self.ball_samples.append((time.monotonic(), self.ball.pos()))

    def move_ball(self, position, cursor):
        old = self.ball.pos()
        self.position_furniture(self.ball, position, self.app.screenAt(cursor))
        if self.ball.pos() != old:
            self.ball.angle += (self.ball.x() - old.x() + .5 * (self.ball.y() - old.y())) / (self.ball.width() / 2)
            self.ball_samples.append((time.monotonic(), self.ball.pos()))
            self.ball.update()

    def release_ball(self):
        self.remember_furniture_position(self.ball, "ball_position")
        if len(self.ball_samples) < 2:
            return
        now = time.monotonic()
        last_time, end = self.ball_samples[-1]
        if now - last_time > .16:
            return
        first_time, start = next(
            (sample for sample in self.ball_samples if .025 <= last_time - sample[0] <= .14),
            self.ball_samples[0],
        )
        delta = end - start
        distance = hypot(delta.x(), delta.y())
        if distance < 2:
            return
        speed = min(680, max(95, distance / max(.04, last_time - first_time)))
        self.stop_tunnel_trip()
        self.stop_toy_chase()
        self.interrupt_icon_layout()
        self.stop_wheel()
        self.leave_hammock()
        self.pet.set_tower_rest(False)
        self.pet.clear_icon()
        self.pet.play(())
        self.pet.set_stage("idle")
        self.ball_screen = self.app.screenAt(self.ball.geometry().center()) or self.app.primaryScreen()
        self.ball_motion = BallRoll(end.x(), end.y(), delta.x() * speed / distance, delta.y() * speed / distance)
        self.ball_tick = self.ball_started = now
        self.ball_can_swat = True
        self.ball_swat_at = None
        self.ball_timer.start()
        self.record_pet_activity()

    def roll_ball(self):
        if not self.ball.isVisible() or self.ball_screen not in self.app.screens():
            self.stop_ball_play()
            return
        now = time.monotonic()
        delta_time = min(.05, now - self.ball_tick)
        self.ball_tick = now
        area = self.ball_screen.availableGeometry()
        motion = self.ball_motion
        x, y = motion.x, motion.y
        motion.advance(delta_time, (area.left(), area.top(), area.right() - self.ball.width() + 1,
                                    area.bottom() - self.ball.height() + 1))
        self.ball.move(round(motion.x), round(motion.y))
        self.ball.angle += (motion.x - x + .5 * (motion.y - y)) / (self.ball.width() / 2)
        self.ball.update()
        target = self.ball.geometry().center()
        delta = target - self.pet.geometry().center()
        distance = hypot(delta.x(), delta.y())
        reach = 19 * self.pet.scale
        if self.ball_swat_at is not None:
            elapsed = now - self.ball_swat_at
            self.pet.show_feather_pose("swat", elapsed / .36)
            if elapsed >= .12 and self.ball_can_swat:
                if distance <= reach + 5 * self.pet.scale:
                    self.ball_can_swat = False
                    direction = 1 if delta.x() >= 0 else -1
                    motion.vx = 300 * direction
                    motion.vy = max(-140, min(140, delta.y() * 4))
                else:
                    self.ball_swat_at = None
                    self.pet.show_feather_pose("")
            if elapsed >= .36:
                self.ball_swat_at = None
                self.pet.show_feather_pose("")
        elif self.ball_can_swat:
            if distance <= reach and motion.speed < 240:
                self.ball_swat_at = now
                self.pet.toy_moving = False
                self.pet.direction = 1 if delta.x() >= 0 else -1
                self.pet.show_feather_pose("swat")
            elif distance > reach:
                self.follow_play_target(target, delta, distance, reach - self.pet.scale * 3)
            elif self.pet.toy_moving:
                self.pet.toy_moving = False
                self.pet.update()
        if now - self.ball_started > 12 or (not self.ball_can_swat and not motion.speed and self.ball_swat_at is None):
            self.stop_ball_play()

    def stop_ball_play(self):
        if self.ball_timer.isActive():
            self.ball_timer.stop()
            self.ball_motion = None
            self.pet.toy_moving = False
            self.pet.show_feather_pose("")
            self.remember_furniture_position(self.ball, "ball_position")
            self.schedule_random()

    def furniture_in_use(self):
        if self.pet.yard:
            return self.dog_props[self.pet.yard]
        if self.pet.hammock_rest:
            return self.hammock
        if self.pet.wheel_running:
            return self.wheel
        if self.pet.tower_rest:
            return self.tower
        return None

    def align_pet_to_furniture(self, furniture):
        if isinstance(furniture, maltese.DogFurniture):
            self.pet.move(furniture.pos())
            self.pet.raise_()
            return
        if furniture is self.hammock:
            self.follow_hammock(furniture.angle)
            self.pet.raise_()
            return
        origin = furniture.perch() - QPoint(self.pet.width() // 2, 40 * self.pet.scale)
        if furniture is self.tower and self.pet.tower_rest == "dismount":
            screen = self.app.screenAt(furniture.perch()) or self.app.primaryScreen()
            area = screen.availableGeometry()
            bounds = furniture.geometry()
            gap = max(2, self.pet.scale * 2)
            right = bounds.right() + 1 + gap
            left = bounds.left() - self.pet.width() - gap
            floor = bounds.bottom() + 1 - 40 * self.pet.scale
            if right + self.pet.width() <= area.right() + 1:
                target = right
            elif left >= area.left():
                target = left
            else:
                room_right = area.right() - bounds.right()
                room_left = bounds.left() - area.left()
                target = right if room_right >= room_left else left
            self.pet.direction = 1 if target == right else -1
            progress = self.pet.tower_wake_progress
            side = progress * (2 - progress)
            drop = max(0.0, (progress - .30) / .70)
            x = round(origin.x() + (target - origin.x()) * side)
            y = round(origin.y() + (floor - origin.y()) * drop ** 1.65
                      - self.pet.scale * 2 * sin(pi * drop))
            self.keep_pet_on_screen(QPoint(x, y), screen)
            return
        self.pet.move(origin)
        self.pet.raise_()

    def open_screen_capture(self):
        self.record_pet_activity()
        windows = Path(os.environ.get("SystemRoot", r"C:\Windows"))
        desktop_tool = windows / "System32" / "SnippingTool.exe"
        target = str(desktop_tool) if desktop_tool.is_file() else r"shell:AppsFolder\Microsoft.ScreenSketch_8wekyb3d8bbwe!App"
        try:
            os.startfile(target)
        except OSError:
            self.tray.showMessage(tr("모루 · 화면 캡처"), tr("캡처 도구를 열 수 없어요. Windows에서 Win+Shift+S를 눌러 보세요."))

    def open_task_manager(self):
        self.record_pet_activity()
        windows = Path(os.environ.get("SystemRoot", r"C:\Windows"))
        try:
            os.startfile(str(windows / "System32" / "Taskmgr.exe"))
        except OSError:
            self.tray.showMessage(tr("모루 · 작업 관리자"), tr("작업 관리자를 열 수 없어요. Ctrl+Shift+Esc를 눌러 보세요."))

    def open_chat(self):
        self.record_pet_activity()
        self.show_pet()
        self.position_chat()
        self.chat.showNormal()
        self.chat.raise_()
        self.chat.activateWindow()
        self.chat.input.setFocus(Qt.OtherFocusReason)
        QTimer.singleShot(0, lambda: self.chat.input.setFocus(Qt.OtherFocusReason))

    def position_chat(self):
        pet = self.pet.geometry()
        screen = self.app.screenAt(pet.center()) or self.app.primaryScreen()
        area = screen.availableGeometry().adjusted(8, 8, -8, -8)
        width = min(self.cfg["chat_width"], area.width(), max(self.chat.minimumWidth(), area.width() - pet.width() - 4))
        height = min(self.cfg["chat_height"], area.height())
        rightmost = area.right() - width + 1
        x = min(pet.right() + 5, rightmost)
        if (not self.furniture_in_use() and not self.toy_follow.isActive() and not self.ball_timer.isActive()
                and self.tunnel_trip is None and self.portal_trip is None
                and x <= pet.right() and x - pet.width() - 4 >= area.left()):
            self.pet.move(x - pet.width() - 4, pet.top())
        y = min(max(pet.top() - height + 84, area.top()), area.bottom() - height + 1)
        self.chat.setGeometry(x, y, width, height)
        self.chat.tail_y = min(height - 25, max(28, pet.top() + pet.height() // 3 - y))
        self.chat.update()

    def show_pet(self):
        if not self.pet.isVisible():
            self.place()
            self.pet.show()
            if self.notification_notice is None:
                self.show_notification_notice()
            for number, option in self.dog_yard.items():
                if option.isChecked():
                    self.toggle_dog_prop(number, True)
            if self.tower_action.isChecked():
                self.show_furniture(self.tower, "tower_position")
            if self.hammock_action.isChecked():
                self.show_furniture(self.hammock, "hammock_position")
            if self.wheel_action.isChecked():
                self.show_furniture(self.wheel, "wheel_position")
            if self.toy_action.isChecked():
                self.show_furniture(self.toy, "toy_position")
            if self.ball_action.isChecked():
                self.show_furniture(self.ball, "ball_position")
            if self.tunnel_action.isChecked():
                self.show_tunnel()
            self.record_pet_activity()
        self.pet.raise_()

    def hide_pet(self):
        if not self.pet.isVisible():
            return
        self.music.finish()
        self.chat.hide()
        self.close_download_notice()
        self.prank_action.setChecked(False)
        self.interrupt_icon_layout()
        self.record_pet_activity()
        was_playing = self.pet.file_play
        self.pet.clear_icon()
        if was_playing:
            self.pet.play(())
        self.jobs.cancel("icon")
        self.jobs.cancel("delivery")
        self.pet.set_tower_rest(False)
        self.tower.hide()
        self.leave_hammock()
        self.hammock.hide()
        self.stop_wheel()
        self.wheel.hide()
        self.stop_toy_chase()
        self.toy.hide()
        self.stop_ball_play()
        self.ball.hide()
        self.stop_tunnel_trip()
        self.tunnel.hide()
        self.leave_dog_yard()
        for prop in self.dog_props.values():
            prop.hide()
        self.pet.hide()
        if self.notification_current:
            self.notification_queue.appendleft(self.notification_current)
        self.close_notification_notice()
        shortcut = "Ctrl+Alt+M / " if self.has_hotkey else ""
        self.tray.showMessage(tr("모루를 숨겼어요"), shortcut + tr("작업 표시줄의 ∧ 안에 있는 모루 아이콘으로 다시 표시할 수 있어요."))

    def tray_activated(self, reason):
        if reason == QSystemTrayIcon.Trigger:
            self.show_pet()
        elif reason == QSystemTrayIcon.DoubleClick:
            self.open_chat()

    def schedule_random(self):
        if (self.cfg["random_actions"] and not self.pet.yard and not self.music.active and not self.furniture_in_use() and not self.toy_follow.isActive()
                and not self.ball_timer.isActive() and self.tunnel_trip is None and self.portal_trip is None
                and not self.manual_walk):
            self.random_timer.start(ROAM_IDLE_MS)
        else:
            self.random_timer.stop()

    def record_pet_activity(self):
        self.manual_walk = False
        self.stop_portal()
        self.pet.stop_roaming()
        self.schedule_random()

    def can_roam(self):
        return (self.cfg["random_actions"] and not self.pet.yard and not self.music.active and self.pet.isVisible() and not self.focus_until and not self.furniture_in_use()
                and not self.toy_follow.isActive() and not self.ball_timer.isActive() and self.icon_trip is None
                and self.tunnel_trip is None and self.portal_trip is None and not self.manual_walk
                and not self.chat.isVisible() and not self.menu.isVisible() and not self.tray_menu.isVisible()
                and self.pet.origin is None and self.pet.landing_tick is None
                and self.pet.stage == "idle" and not self.pet.action and not self.pet.ghost)

    def random_action(self):
        if self.can_roam():
            self.random_timer.stop()
            self.pet.start_roaming()
        else:
            self.schedule_random()

    def choose_roaming_action(self):
        if self.manual_walk:
            self.manual_walk = False
            self.remember_position(self.pet.pos())
            return
        if not self.can_roam():
            self.schedule_random()
            return
        if (time.monotonic() - self.last_portal_at >= PORTAL_COOLDOWN
                and random.random() < PORTAL_CHANCE and self.start_portal()):
            return
        if not self.random_actions:
            self.random_actions = list(range(1, len(ACTIONS) + 1))
            random.shuffle(self.random_actions)
            if self.random_actions[-1] == self.last_random_action:
                self.random_actions[0], self.random_actions[-1] = self.random_actions[-1], self.random_actions[0]
        self.last_random_action = self.random_actions.pop()
        self.pet.play((self.last_random_action,), autonomous=True)

    def resume_roaming(self):
        self.random_action()

    def prepare_manual_movement(self, *, for_layout=False):
        if self.pet.yard:
            self.leave_dog_yard()
        seated = self.furniture_in_use() is not None
        self.stop_tunnel_trip()
        self.stop_toy_chase()
        self.stop_ball_play()
        if for_layout:
            self.stop_icon_trip()
        else:
            self.interrupt_icon_layout()
        self.stop_wheel()
        self.leave_hammock()
        self.pet.set_tower_rest(False)
        self.record_pet_activity()
        self.jobs.cancel("icon")
        self.pet.clear_icon()
        self.pet.play(())
        self.pet.set_stage("idle")
        self.pet.landing_tick = None
        if seated:
            self.place()
        if self.chat.isVisible():
            self.position_chat()

    def start_manual_walk(self):
        self.prepare_manual_movement()
        screen = self.app.screenAt(self.pet.geometry().center()) or self.app.primaryScreen()
        area = screen.availableGeometry()
        available = [direction for direction, room in (
            (-1, self.pet.x() - area.left()), (1, area.right() - self.pet.geometry().right())
        ) if room >= 4 * self.pet.scale]
        if available:
            self.manual_walk = True
            self.random_timer.stop()
            self.pet.direction = random.choice(available)
            self.pet.start_roaming(duration=random.uniform(2.5, 4.0))

    def start_manual_portal(self):
        self.prepare_manual_movement()
        if not self.start_portal(resume_after=False):
            self.tray.showMessage(tr("모루 · 포탈 링"), tr("포탈을 열 자리가 없어요. 모루를 조금 옮겨서 다시 눌러 주세요."))

    def start_portal(self, *, resume_after=True):
        screen = self.app.screenAt(self.pet.geometry().center()) or self.app.primaryScreen()
        obstacles = (self.tower, self.hammock, self.wheel, self.toy, self.ball, self.tunnel,
                     self.download_notice, self.notification_notice)
        blocks = [widget.geometry() for widget in obstacles if widget and widget.isVisible()]
        path = plan_portal(screen.availableGeometry(), self.pet.geometry(), self.pet.scale,
                           self.pet.direction, blocks, random)
        if path is None:
            return False
        scale, top = self.pet.scale, self.cfg["top"]
        self.portal_trip = PortalTrip(path, self.pet.pos(), PortalRing(path.entrance, scale, top),
                                      PortalRing(path.exit, scale, top, is_exit=True), resume_after)
        self.last_portal_at = time.monotonic()
        self.random_timer.stop()
        self.pet.direction = path.direction
        self.portal_run.start()
        return True

    def animate_portal(self, elapsed):
        trip = self.portal_trip
        if trip is None:
            return
        path = trip.path
        scale = self.pet.scale
        direction = path.direction
        height = QPoint(0, 40 * scale)
        entry = path.entrance - height + QPoint((-40 if direction > 0 else -4) * scale, 0)
        center = QPoint(22 * scale, 0)
        hidden = path.entrance - height - center
        arrival = path.exit - height - center
        outside = arrival + QPoint(direction * 27 * scale, 0)
        entry_open = min(elapsed / 280, (1270 - elapsed) / 240)
        exit_open = min((elapsed - 1130) / 220, (2170 - elapsed) / 430)
        exit_was_visible = trip.exit_ring.isVisible()
        entry_was_visible = trip.entry_ring.isVisible()
        trip.entry_ring.show_progress(entry_open, elapsed / 1050)
        trip.exit_ring.show_progress(exit_open, elapsed / 1050)
        if (not exit_was_visible and trip.exit_ring.isVisible()
                or not entry_was_visible and trip.entry_ring.isVisible()):
            self.pet.raise_()
        if elapsed < 510:
            progress = elapsed / 510
            position = trip.origin + (entry - trip.origin) * progress
            motion = "approach"
        elif elapsed < 1030:
            progress = (elapsed - 510) / 520
            position = entry + (hidden - entry) * (progress * (2 - progress))
            motion = "enter"
        elif elapsed < 1300:
            motion, progress, position = "inside", 0, arrival
        elif elapsed < 1780:
            progress = (elapsed - 1300) / 480
            position = arrival + (outside - arrival) * (progress * progress * (3 - 2 * progress))
            motion = "exit"
        else:
            motion, progress, position = "", 1, outside
        self.pet.move(position)
        self.pet.show_portal_motion(motion, progress)

    def stop_portal(self, *, completed=False):
        trip = self.portal_trip
        if trip is None:
            return
        self.portal_trip = None
        self.portal_run.stop()
        if not completed:
            if self.pet.portal_motion in ("enter", "inside"):
                self.pet.move(trip.origin)
            elif self.pet.portal_motion == "exit":
                direction = trip.path.direction
                self.pet.move(trip.path.exit + QPoint((5 if direction > 0 else -49) * self.pet.scale,
                                                      -40 * self.pet.scale))
        for ring in (trip.entry_ring, trip.exit_ring):
            ring.close()
            ring.deleteLater()
        self.pet.show_portal_motion("")
        if not completed:
            self.schedule_random()

    def finish_portal(self):
        trip = self.portal_trip
        if trip is not None:
            self.stop_portal(completed=True)
            self.remember_position(self.pet.pos())
            if trip.resume_after:
                self.resume_roaming()

    def roots(self):
        return (EXAMPLES,) if self.cfg["examples"] else ()

    def default_search_roots(self):
        return personal_folders()

    def search_status(self):
        return tr("{n}개 파일 · 내 PC 파일명 검색").format(n=f"{len(self.docs):,}")

    def reindex(self):
        if "index" in self.jobs.active:
            self.chat.status.setText(tr("색인 갱신이 진행 중입니다."))
            return
        self.invalidate_choices()
        self.jobs.cancel("command")
        self.pet.set_stage("idle")
        self.chat.status.setText(tr("파일명 목록을 준비하고 있어요…"))
        roots = (*self.roots(), *self.default_search_roots())
        self.chat.stop.setEnabled(True)
        self.jobs.start("index", lambda cancel: scan((), {}, cancel, metadata_roots=roots))

    def invalidate_choices(self):
        self.pending = None
        if self.file_results is not None:
            self.file_results.setEnabled(False)
            self.file_results = None

    def cancel(self):
        for channel in ("index", "command", "chatgpt", "delivery", "icon"):
            self.jobs.cancel(channel)
        self.invalidate_choices()
        self.deferred = None
        self.pet.set_stage("idle")
        self.chatgpt_pending = None
        self.chat.stop.setEnabled(False)
        self.chat.status.setText(tr("취소됨 · 활성 색인 {n}개").format(n=len(self.docs)))
        self.chat.card(tr("모루"), tr("요청을 취소했다냥"))

    def submit(self, text, mode=None):
        self.stop_portal()
        self.stop_tunnel_trip()
        self.chat.card(tr("나"), text, user=True)
        now = datetime.now()
        query = reminder_query(text)
        if query is not None:
            self.answer_reminder_query(query, now.date())
            return
        alarm = parse_alarm(text, now)
        if alarm is not None:
            if alarm.when is None:
                message = tr("시간을 다시 입력해 줘냥. “10분 뒤에 확인하라고 알려줘”나 “평일 오후 6시 알람”이라고 해 보라냥.")
            else:
                self.add_alarm(alarm.when, alarm.message, alarm.repeat)
                message = tr("{time}에 알려줄게냥.").format(time=alarm_timestamp(alarm.when)) + "\n" + i18n.alarm_text(alarm.message)
            self.chat.card(tr("모루 알람"), message)
            return
        mode = mode or self.chat.mode.currentData()
        if mode == "chatgpt":
            self.submit_chatgpt(text)
            return
        self.invalidate_choices()
        self.jobs.cancel("delivery")
        command = parse(text, self.cfg["shortcuts"])
        if command.kind == "chat":
            self.submit_chatgpt(command.query)
            return
        if command.kind in ("action", "greet"):
            self.deferred = None
            self.jobs.cancel("command")
            self.latest_command = command
            if 1 in command.actions or 2 in command.actions:
                if "오른쪽" in text:
                    self.pet.direction = 1
                elif "왼쪽" in text:
                    self.pet.direction = -1
            self.update_stop_button()
            self.show_result(pet_reply({"command": command})["result"])
            return
        if "index" in self.jobs.active and not (
            command.kind in ("find", "copy", "path", "folder") and command.query
        ):
            self.deferred = text
            self.chat.card(tr("모루"), tr("파일명 목록이 준비되면 마지막 요청을 처리할게냥"))
            return
        self.run(command, text)

    def refresh_chatgpt_hint(self):
        remote = self.chat.mode.currentData() == "chatgpt"
        status = self.chatgpt_status()
        self.chat.chatgpt_hint.setText(status if remote else tr("PC 안에서 처리"))
        self.chat.input.setPlaceholderText(tr("ChatGPT에 보낼 질문") if remote else tr("파일명, 일정 또는 모루 행동 입력"))

    def waiting_for_chatgpt(self, text, mode):
        if self.local_time_request(text):
            return False
        return "chatgpt" in self.jobs.active and (
            mode == "chatgpt" or parse(text, self.cfg["shortcuts"]).kind == "chat"
        )

    def chatgpt_status(self):
        if self.subscription.connected():
            return tr(self.chatgpt_health) or tr("로그인됨 · 답변 미확인")
        if self.subscription.active:
            return tr("구독 승인 또는 재로그인 필요")
        return tr("ChatGPT 미연결")

    def submit_chatgpt(self, prompt):
        if not self.subscription.connected() or not prompt:
            card = self.chat.card("ChatGPT", tr("계정 관리에서 로그인과 구독 사용 승인을 마쳐 달라냥"))
            card.addWidget(button(tr("계정 관리"), lambda: self.chatgpt_settings(self.chat)))
            return
        account = self.subscription.active
        model = self.cfg["chatgpt_models"].get(account, "")
        turn = {"role": "user", "content": prompt}
        history = [*self.chatgpt_history[-8:], turn]
        self.chatgpt_pending = turn
        self.chat.stop.setEnabled(True)
        self.chat.status.setText(tr("모루가 생각하고 있어요…"))
        self.jobs.start("chatgpt", lambda cancel: self.subscription.answer(account, model, history, cancel))

    def run(self, command, text="", selected=None, *, seen_paths=frozenset(), force_choice=False):
        self.latest_command = command
        if command.kind in ("action", "greet"):
            stage = "idle"
        elif command.kind == "copy" and (selected or (command.refer and self.current)):
            stage = "copy"
        else:
            stage = "attention"
        self.pet.set_stage(stage)
        self.chat.stop.setEnabled(True)
        self.chat.status.setText(tr("요청을 처리하고 있어요…"))
        drives = local_drives()
        indexed = (*self.roots(), *self.default_search_roots())
        state = dict(command=command, text=text, selected=selected, current=self.current, docs=self.docs,
                     roots=(*indexed, *drives),
                     shortcuts=self.cfg["shortcuts"], drives=drives, fresh_roots=indexed,
                     filename_embeddings=self.filename_embeddings, seen_paths=seen_paths,
                     search_order=self.cfg["file_search_order"], force_choice=force_choice,
                     excluded=tuple(root.resolve() for root in (*indexed, *system_search_exclusions())))
        self.jobs.start("command", lambda cancel, progress: invoke(
            self.graph, {**state, "cancel": cancel, "progress": progress}
        ), with_progress=True)

        def searching():
            if self.pet.stage == "attention" and "command" in self.jobs.active:
                self.pet.set_stage("search")

        if stage == "attention":
            QTimer.singleShot(270, searching)

    def on_progress(self, channel, serial, stage):
        job = self.jobs.active.get(channel)
        if job and job[0] == serial and channel == "natural-pack":
            if self.natural_settings_refresh:
                self.natural_settings_refresh(tr("자연스러운 한국어 음성 팩을 받는 중 · {stage}%").format(stage=stage))
            return
        if job and job[0] == serial and stage == "copy":
            self.pet.set_stage("copy")
            self.chat.status.setText(tr("바탕화면에 복사하고 있어요…"))
        elif job and job[0] == serial and stage == "broader":
            self.pet.set_stage("search")
            self.chat.status.setText(tr("로컬 드라이브에서 비슷한 파일명을 찾고 있어요…"))
        elif job and job[0] == serial and stage == "semantic":
            self.pet.set_stage("search")
            self.chat.status.setText(tr("파일명의 뜻이 비슷한 후보를 확인하고 있어요…"))

    def select(self, doc, command):
        if command is not self.pending:
            return
        self.invalidate_choices()
        self.run(command, selected=doc)

    def next_file_page(self, command, seen_paths):
        if command is self.pending:
            self.run(command, seen_paths=seen_paths, force_choice=True)

    def change_file_search_order(self, order):
        self.cfg["file_search_order"] = order
        self.save()
        if self.file_results is not None and self.pending is not None:
            self.file_results.begin_reorder()
            self.run(self.pending, force_choice=True)
        elif "command" in self.jobs.active and self.latest_command and self.latest_command.kind == "find":
            self.run(self.latest_command, force_choice=True)

    def on_job(self, channel, serial, value, error):
        if not self.jobs.accept(channel, serial):
            return
        self.update_stop_button()
        if channel == "downloads":
            self.download_scan_finished(value)
            return
        if channel == "desktop-layout":
            self.show_icon_layout(value, error)
            return
        if channel == "desktop-drop":
            self.finish_icon_drop(value, error)
            return
        if channel == "speech-play":
            if error and not isinstance(error, Cancelled):
                if self.natural_settings_refresh:
                    self.natural_settings_refresh(tr("목소리를 재생할 수 없어요. {error}").format(error=tr(str(error))))
                else:
                    self.chat.card(tr("목소리 오류"), tr(str(error)))
            return
        if channel == "natural-pack":
            if error is None:
                self.cfg["natural_voice_path"] = str(value)
                self.cfg["speak_style"] = "natural"
                self.save()
                self.refresh_speech()
                message = tr("자연스러운 한국어 음성 팩을 설치했어요.")
            else:
                message = tr("음성 팩을 설치하지 못했어요. {error}").format(error=tr(str(error)))
            if self.natural_settings_refresh:
                self.natural_settings_refresh(message)
            elif not isinstance(error, Cancelled):
                self.tray.showMessage(tr("모루 · 한국어 음성 팩"), message)
            return
        if channel == "chatgpt":
            self.chat.status.setText(self.search_status())
            turn, self.chatgpt_pending = self.chatgpt_pending, None
            if error is None and turn:
                self.chatgpt_health = "ChatGPT 일부 응답 수신" if value.notice else "ChatGPT 응답 확인됨"
                self.chatgpt_history = [*self.chatgpt_history[-8:], turn, {"role": "assistant", "content": value.text}]
                self.show_result(Result("chatgpt", value.text, actions=(36,)), notice=value.notice)
            elif not isinstance(error, Cancelled):
                self.chatgpt_health = "ChatGPT 응답 오류"
                self.chat.card("ChatGPT", str(error) if isinstance(error, ChatGPTError) else tr("대화 요청을 처리하지 못했어요."))
            self.refresh_chatgpt_hint()
            return
        if channel in ("chatgpt-account", "chatgpt-models", "chatgpt-probe"):
            if channel == "chatgpt-account":
                self.chatgpt_health = ""
            elif channel == "chatgpt-probe":
                self.chatgpt_health = "ChatGPT 응답 확인됨" if error is None and not value.notice else "ChatGPT 응답 오류"
            self.refresh_chatgpt_hint()
            if self.chatgpt_settings_refresh:
                self.chatgpt_settings_refresh(channel, value, error)
            elif error and not isinstance(error, Cancelled):
                self.chat.card("ChatGPT", str(error) if isinstance(error, ChatGPTError) else tr("계정 연결 요청을 처리하지 못했어요."))
            return
        if error:
            if channel == "command" and self.file_results is not None and self.file_results.loading:
                self.file_results.finish_page()
                self.chat.status.setText(tr("다음 목록을 불러오지 못했어요."))
                return
            if not isinstance(error, Cancelled):
                self.pet.set_stage("empty", 20)
                self.chat.card(tr("처리 실패"), tr(str(error)))
                self.chat.status.setText(tr("처리 실패 · 활성 색인 {n}개").format(n=len(self.docs)))
            return
        if channel == "index":
            self.docs = value
            self.initialized = True
            if self.current and not self.current.path.is_file():
                self.set_current(None)
            self.chat.status.setText(self.search_status())
            if self.deferred:
                text, self.deferred = self.deferred, None
                self.run(parse(text, self.cfg["shortcuts"]), text)
        elif channel == "command":
            self.show_result(value)
        elif channel == "icon" and value and not self.pet.ghost:
            row, qt_point, physical = value
            screen = self.app.screenAt(qt_point)
            ratio = screen.devicePixelRatio() if screen else 1
            bounds = QRect(round(qt_point.x() + (row["x"] - physical.x) / ratio),
                           round(qt_point.y() + (row["y"] - physical.y) / ratio),
                           round(row["w"] / ratio), round(row["h"] / ratio))
            self.pet.attach_icon(self.icon_provider.icon(QFileIconProvider.File), row["name"], bounds)
        elif channel == "delivery" and value:
            path, row, origin, physical = value
            if self.pet.stage != "copied":
                return
            screen = self.app.screenAt(origin)
            ratio = screen.devicePixelRatio() if screen else 1
            center = QPoint(round(origin.x() + (row["x"] + row["w"] / 2 - physical.x) / ratio),
                            round(origin.y() + (row["y"] + row["h"] / 2 - physical.y) / ratio))
            if self.app.screenAt(center) != screen:
                return
            ghost = IconGhost(self.icon_provider.icon(QFileInfo(str(path))), path.name, QRect(center, center))
            start = self.pet.geometry().center()
            ghost.move(start)
            ticks = iter(range(1, 11))
            timer = QTimer(ghost, interval=36)

            def land():
                tick = next(ticks, None)
                if tick is None:
                    ghost.close()
                    ghost.deleteLater()
                    return
                delta = ghost.anchor - start
                ghost.move(start + QPoint(round(delta.x() * tick / 10), round(delta.y() * tick / 10)))

            timer.timeout.connect(land)
            timer.start()

    def set_current(self, doc):
        self.current = doc
        tag = " · " + tr("예제") if doc and doc.path.is_relative_to(EXAMPLES) else ""
        self.chat.current.setText(tr("현재 자료 · {name}").format(name=doc.path.name + tag) if doc else tr("현재 자료 없음"))

    def show_result(self, result: Result, *, notice=""):
        if result.doc:
            self.set_current(result.doc)
        self.chat.status.setText(self.search_status())
        kind = result.kind
        stage = {"choice": "choice", "copied": "copied", "shortcut": "path", "path": "path", "folder": "path",
                 "evidence": "answer", "error": "empty", "empty": "empty"}.get(kind, "idle")
        self.pet.set_stage(stage, 0 if kind == "choice" else 27)
        if self.file_results is not None and self.file_results.loading and self.latest_command is self.pending and kind in ("choice", "empty"):
            self.file_results.finish_page(result)
            return
        if kind == "copied":
            QTimer.singleShot(500, lambda: self.drop_copy_prop(result.path) if self.pet.stage == "copied" else None)
        message = result.message if kind == "chatgpt" else (cat_speech(result.message) if i18n.language == "ko" else tr(result.message))
        card = self.chat.card({"choice": tr("파일명 검색 결과"), "copied": tr("복사 완료"), "selected": tr("선택한 파일"),
                              "evidence": tr("문서 근거 검색"), "error": tr("파일 작업 실패"), "path": tr("경로 안내")
                              }.get(kind, tr("모루")), "" if result.candidates else message, show_top=bool(result.candidates))
        if notice:
            card.addWidget(label(notice, "status", selectable=True))
        if result.candidates:
            command = self.latest_command
            self.pending = command
            self.file_results = FileSearchResults(result)
            self.file_results.selected.connect(lambda doc: self.select(doc, command))
            self.file_results.more_requested.connect(lambda seen: self.next_file_page(command, seen))
            card.addWidget(self.file_results)
            self.chat.stop.setEnabled(True)
        for passage in result.passages:
            card.addWidget(label(f"{result.doc.path.name} · {i18n.position(passage.position)}", "label"))
            card.addWidget(label(passage.text, selectable=True))
        if result.path:
            if kind in ("copied", "shortcut"):
                card.addWidget(label(f"{tr('원본')} · {result.doc.path}\n{tr('바탕화면')} · {result.path}", selectable=True))
            else:
                card.addWidget(label(str(result.path), selectable=True))
            buttons = QHBoxLayout()
            buttons.addWidget(button(tr("파일 열기"), lambda: self.open_file(result.path), "openFile"))
            buttons.addWidget(button(tr("폴더 열기"), lambda: self.open_folder(result.path), "openFolder"))
            buttons.addWidget(button(tr("경로 복사"), lambda: self.copy_path(result.path), "copyPath"))
            card.addLayout(buttons)
            if result.doc and kind not in ("copied", "shortcut"):
                copy = button(tr("파일 복사"), lambda: self.copy_selected(result.doc), "copyFile")
                copy.setToolTip(tr("바탕화면에 파일 사본 만들기"))
                card.addWidget(copy, 0, Qt.AlignLeft)
            if kind == "folder":
                self.open_folder(result.path)
        if result.actions:
            self.perform(result.actions)
        if self.speech and not self.focus_until:
            self.speech.say(message)

    def copy_selected(self, doc):
        self.invalidate_choices()
        self.deferred = None
        self.run(Command("copy"), selected=doc)

    def drop_copy_prop(self, path):
        if os.name != "nt":
            return
        origin, physical = self.cursor_pair()
        if physical is None:
            return

        def locate(cancel):
            row = desktop_icon_at(name=path.name, stem=path.stem)
            return (path, row, origin, physical) if row else None

        self.jobs.start("delivery", locate)

    def open_file(self, path):
        if not path.is_file() or not QDesktopServices.openUrl(QUrl.fromLocalFile(str(path))):
            self.chat.card(tr("파일 열기 실패"), str(path))

    def configure_downloads(self):
        self.download_check.stop()
        self.jobs.cancel("downloads")
        if self.download_watch.directories():
            self.download_watch.removePaths(self.download_watch.directories())
        self.download_tracker = None
        self.close_download_notice()
        if self.cfg["download_alerts"]:
            try:
                self.download_tracker = DownloadTracker(downloads_path())
            except OSError:
                return
            self.scan_downloads()

    def scan_downloads(self):
        if self.download_tracker is None:
            return
        if "downloads" in self.jobs.active:
            self.download_check.start(240)
            return
        folder = self.download_tracker.folder
        self.jobs.start("downloads", lambda cancel: read_downloads(folder))

    def download_scan_finished(self, snapshot):
        if self.download_tracker is None:
            return
        if snapshot is None:
            self.download_check.start(5000)
            return
        path = str(self.download_tracker.folder)
        if path not in self.download_watch.directories() and not self.download_watch.addPath(path):
            self.download_check.start(5000)
        for file in self.download_tracker.update(snapshot, time.monotonic()):
            self.announce_download(file)
        if self.download_tracker.pending:
            self.download_check.start(900)

    def announce_download(self, path):
        card = self.chat.card(tr("다운로드 마중"), path.name)
        card.addLayout(self.download_buttons(path))
        if self.focus_until:
            return
        if not self.pet.isVisible():
            self.tray.showMessage(tr("모루 · 다운로드 마중"), path.name)
            return
        self.close_download_notice()
        notice = NotificationBubble(tr("다운로드 마중"), FileNameLabel(path.name), top=self.cfg["top"],
                                    download_actions=self.download_buttons(path, dismiss=True))
        notice.dismissed.connect(self.close_download_notice)
        self.download_notice = notice
        self.position_notification_notices()
        notice.show()
        self.download_notice_timer.start(9500)

    def download_buttons(self, path, *, dismiss=False):
        def open_with(callback):
            callback(path)
            if dismiss:
                self.close_download_notice()

        actions = QHBoxLayout()
        actions.addWidget(button(tr("파일 열기"), lambda: open_with(self.open_file), "downloadOpenFile"))
        actions.addWidget(button(tr("폴더 열기"), lambda: open_with(self.open_folder), "downloadOpenFolder"))
        return actions

    def close_download_notice(self):
        self.download_notice_timer.stop()
        if self.download_notice is not None:
            self.download_notice.close()
            self.download_notice.deleteLater()
            self.download_notice = None

    def add_alarm(self, when, message, repeat=""):
        self.cfg["alarms"][uuid.uuid4().hex] = {
            "when": when.timestamp(), "text": message, "repeat": repeat,
        }
        self.save()

    def scheduled_alarms(self):
        entries = []
        for key, alarm in self.cfg["alarms"].items():
            try:
                when = datetime.fromtimestamp(alarm["when"])
                message = alarm["text"]
                repeat = alarm.get("repeat", "")
                if isinstance(message, str) and repeat in ("", "daily", "weekdays"):
                    entries.append((when, key, i18n.alarm_text(message), repeat))
            except (AttributeError, KeyError, TypeError, ValueError, OverflowError, OSError):
                continue
        return sorted(entries)

    def check_alarms(self):
        if not self.cfg["alarms"]:
            return
        now = datetime.now()
        due = []
        for when, key, message, repeat in self.scheduled_alarms():
            if when > now:
                break
            due.append(message)
            if repeat:
                self.cfg["alarms"][key]["when"] = next_occurrence(when, repeat, now).timestamp()
            else:
                del self.cfg["alarms"][key]
        if due:
            self.save()
            self.app.beep()
        for message in due:
            self.chat.card(tr("모루 알람"), message)
            self.queue_notification(tr("모루 알람"), message, alarm=True)
        if due:
            self.alarms_changed()

    def alarms_changed(self):
        refresh = getattr(self, "alarm_settings_refresh", None)
        if refresh:
            refresh()

    def manage_reminders(self):
        self.record_pet_activity()

        def changed():
            self.save()
            self.check_reminders()

        dialog = ReminderDialog(self.pet, self.cfg["reminders"], changed)
        dialog.exec()
        dialog.deleteLater()

    def check_reminders(self, now=None):
        records = self.cfg["reminders"]
        if not records:
            return
        now = now or datetime.now()
        today = now.date()
        due = []
        for key, reminder in read_reminders(records).items():
            target = reminder.due(now)
            if target is None:
                continue
            records[key] = replace(reminder, sent=(*reminder.sent[-3:], today)).as_record()
            due.append((target, reminder.title))
        if not due:
            return
        self.save()
        for target, title in sorted(due):
            message = f"{countdown(target, today)}   {title}\n{i18n.calendar_date(target, year=True)}"
            self.chat.card(tr("일정 리마인더"), message)
            self.queue_notification(tr("일정 리마인더"), message, alarm=True)

    @staticmethod
    def local_time_request(text):
        return reminder_query(text) is not None or parse_alarm(text, datetime.now()) is not None

    def answer_reminder_query(self, query, today):
        rows = matching_reminders(read_reminders(self.cfg["reminders"]), query, today)
        if rows:
            message = "\n".join(f"{countdown(target, today)}   {reminder.title} · {i18n.calendar_date(target, year=True)}"
                                for _, reminder, target in rows[:4])
        elif query == "오늘":
            message = tr("오늘은 등록된 일정이 없다냥.")
        elif query:
            message = tr("‘{query}’ 일정을 못 찾았다냥. 일정 관리에서 이름을 확인해 줘냥.").format(query=query)
        else:
            message = tr("다가오는 일정이 없다냥.")
        card = self.chat.card(tr("일정 관리"), message)
        card.addWidget(button(tr("일정 관리 열기"), self.manage_reminders))

    def app_notifications_received(self, apps, notices):
        known = self.cfg["notification_names"]
        if any(known.get(key) != name for key, name in apps.items()):
            known.update(apps)
            self.save()
        refresh = getattr(self, "notification_settings_refresh", None)
        if refresh:
            refresh()
        for key, name, message in notices:
            if self.cfg["notification_apps"].get(key):
                self.queue_notification(name, message, app_id=key)

    def queue_notification(self, title, message, *, alarm=False, app_id=""):
        self.notification_queue.append((title, message, alarm, app_id))
        if not self.pet.isVisible():
            if alarm:
                self.tray.showMessage(title, message)
            return
        if self.notification_notice is None:
            self.show_notification_notice()

    def show_notification_notice(self):
        while self.notification_queue:
            title, message, alarm, app_id = self.notification_queue.popleft()
            if not app_id or (self.cfg["notification_enabled"] and self.cfg["notification_apps"].get(app_id)):
                break
        else:
            return
        notice = NotificationBubble(title, message, alarm=alarm, top=self.cfg["top"])
        notice.setProperty("notificationApp", app_id)
        notice.dismissed.connect(self.close_notification_notice)
        if alarm:
            def snooze():
                self.add_alarm(datetime.now() + timedelta(minutes=5), message)
                self.alarms_changed()
                self.close_notification_notice()

            notice.snoozed.connect(snooze)
        self.notification_notice = notice
        self.notification_current = (title, message, alarm, app_id)
        self.position_notification_notices()
        notice.show()

    def position_notification_notices(self):
        alarm, download = self.notification_notice, self.download_notice
        if alarm is None and download is None:
            return
        pet = self.pet.geometry()
        screen = self.app.screenAt(pet.center()) or self.app.primaryScreen()
        area = screen.availableGeometry()
        if alarm is not None:
            alarm.place_near(pet, area)
        if download is not None:
            download.place_near(pet, area, avoid=alarm.geometry() if alarm is not None else None)

    def close_notification_notice(self):
        if self.notification_notice:
            self.notification_notice.close()
            self.notification_notice.deleteLater()
            self.notification_notice = None
            self.notification_current = None
        if self.pet.isVisible():
            self.show_notification_notice()
            if self.notification_notice is None:
                self.position_notification_notices()

    def notification_settings(self, parent):
        dialog = QDialog(parent)
        dialog.setWindowTitle(tr("알림 마중 · 모루 알람"))
        dialog.resize(440, 480)
        layout = QVBoxLayout(dialog)
        enabled = QCheckBox(tr("다른 앱 알림을 모루 옆에 표시"))
        enabled.setChecked(self.cfg["notification_enabled"])
        layout.addWidget(enabled)
        status = label("", "sub")
        status.setWordWrap(True)
        layout.addWidget(status)
        permission = button(tr("Windows 알림 접근 허용"), self.notification_bridge.request_access)
        layout.addWidget(permission)
        apps = QListWidget(objectName="notificationApps")
        apps.setAccessibleName(tr("알림을 받을 앱"))
        layout.addWidget(apps)
        hint = label(tr("“모루야, 10분 뒤에 빨래 꺼내라고 알려줘” 또는 “평일 오후 6시 알람 맞춰줘”"), "sub")
        hint.setWordWrap(True)
        layout.addWidget(hint)
        alarms = QListWidget(objectName="scheduledAlarms")
        alarms.setAccessibleName(tr("예약된 모루 알람"))
        layout.addWidget(alarms)
        actions = QHBoxLayout()

        def remove_alarm():
            item = alarms.currentItem()
            if item and self.cfg["alarms"].pop(item.data(Qt.UserRole), None):
                self.save()
                refresh_alarms()

        delete = button(tr("선택한 알람 취소"), remove_alarm)
        actions.addWidget(delete)
        actions.addStretch()
        actions.addWidget(button(tr("닫기"), dialog.accept))
        layout.addLayout(actions)
        alarms.currentItemChanged.connect(lambda item, _old: delete.setEnabled(item is not None))

        def refresh_alarms():
            alarms.clear()
            for when, key, message, repeat in self.scheduled_alarms():
                series = {"daily": " · " + tr("매일"), "weekdays": " · " + tr("평일")}.get(repeat, "")
                item = QListWidgetItem(f"{alarm_timestamp(when)}{series} · {message}", alarms)
                item.setData(Qt.UserRole, key)
            delete.setEnabled(False)

        def refresh_apps():
            names = self.cfg["notification_names"]
            existing = {apps.item(row).data(Qt.UserRole) for row in range(apps.count())}
            previous = apps.blockSignals(True)
            for key in sorted(names.keys() - existing, key=lambda item: str(names[item]).casefold()):
                item = QListWidgetItem(str(names[key]), apps)
                item.setData(Qt.UserRole, key)
                item.setToolTip(key)
                item.setCheckState(Qt.Checked if self.cfg["notification_apps"].get(key) else Qt.Unchecked)
            apps.blockSignals(previous)
            apps.setEnabled(enabled.isChecked())
            state = self.notification_bridge.status
            permission.setVisible(enabled.isChecked() and state in ("needed", "denied", "allowed"))
            permission.setText(tr("Windows 알림 권한 설정 열기") if state in ("denied", "allowed") else tr("Windows 알림 접근 허용"))
            status.setText({
                "off": tr("알림을 켜면 이곳에서 받을 앱을 고를 수 있어요."),
                "missing": tr("다른 앱 알림을 받으려면 모루 알림 마중 Windows 구성 요소를 설치해 주세요."),
                "starting": tr("Windows 알림에 연결하는 중이에요."),
                "needed": tr("Windows에서 모루의 알림 접근을 허용해 주세요."),
                "denied": tr("Windows 권한 설정에서 모루 알림 마중을 허용해 주세요."),
                "allowed": tr("받을 앱을 체크해 주세요. Windows에 알림을 보낸 앱이 여기에 나타나요."),
                "error": tr("Windows 알림에 연결하지 못했어요. 알림 마중을 껐다 다시 켜 보세요."),
            }.get(state, ""))

        def update_bridge():
            self.save()
            self.notification_bridge.configure(self.cfg["notification_enabled"], self.cfg["notification_apps"])
            self.notification_queue = deque(
                item for item in self.notification_queue
                if not item[3] or (enabled.isChecked() and self.cfg["notification_apps"].get(item[3]))
            )
            notice = self.notification_notice
            if notice:
                app_id = notice.property("notificationApp")
                if app_id and (not enabled.isChecked() or not self.cfg["notification_apps"].get(app_id)):
                    self.close_notification_notice()
            refresh_apps()

        def choose_app(item):
            self.cfg["notification_apps"][item.data(Qt.UserRole)] = item.checkState() == Qt.Checked
            update_bridge()

        def toggle(value):
            self.cfg["notification_enabled"] = value
            update_bridge()

        apps.itemChanged.connect(choose_app)
        enabled.toggled.connect(toggle)
        self.notification_settings_refresh = refresh_apps
        self.alarm_settings_refresh = refresh_alarms
        self.notification_bridge.status_changed.connect(refresh_apps)
        refresh_apps()
        refresh_alarms()
        try:
            dialog.exec()
        finally:
            self.notification_bridge.status_changed.disconnect(refresh_apps)
            self.notification_settings_refresh = None
            self.alarm_settings_refresh = None

    def open_folder(self, path):
        try:
            if not path.exists():
                raise FileNotFoundError(path)
            if os.name == "nt":
                subprocess.Popen(["explorer.exe", "/select,", str(path)])
            else:
                QDesktopServices.openUrl(QUrl.fromLocalFile(str(path.parent)))
        except OSError as exc:
            self.chat.card(tr("폴더 열기 실패"), str(exc))

    def copy_path(self, path):
        self.app.clipboard().setText(str(path))
        self.chat.status.setText(tr("경로를 클립보드에 복사했어요."))

    def natural_model(self):
        location = self.cfg["natural_voice_path"] or os.getenv("MORU_NATURAL_VOICE_PATH")
        if location and natural_pack_ready(Path(location)):
            return Path(location)
        bundled = PROJECT / "moru" / "assets" / "voice" / NATURAL_PACK_NAME
        return bundled if natural_pack_ready(bundled) else self.home / "speech" / NATURAL_PACK_NAME

    def make_speech(self, parent, volume, rate, style):
        if style == "natural" and natural_pack_ready(self.natural_model()):
            return NaturalSpeech(parent, self.jobs, self.natural_model(), volume, rate)
        try:
            from PySide6.QtTextToSpeech import QTextToSpeech
        except ImportError:
            return None
        speech = QTextToSpeech(parent)
        engines = dict.fromkeys((speech.engine(), *QTextToSpeech.availableEngines()))
        for engine in engines:
            if engine != speech.engine() and not speech.setEngine(engine):
                continue
            locale = next((value for value in speech.availableLocales() if value.language() == QLocale.Korean), None)
            if locale is not None:
                speech.setLocale(locale)
                speech.setVolume(volume / 100)
                speech.setRate(max(-1, min(1, rate / 100 - .06)))
                speech.setPitch(SPEECH_STYLES.get(style, SPEECH_STYLES["natural"])[1])
                return speech
        speech.deleteLater()
        return None

    def refresh_speech(self):
        if self.speech:
            self.speech.stop()
            self.speech.deleteLater()
        self.speech = self.make_speech(
            self.chat, self.cfg["volume"], self.cfg["speak_rate"], self.cfg["speak_style"]
        ) if self.cfg["speak"] else None

    def update_stop_button(self):
        self.chat.stop.setEnabled(
            self.pending is not None or self.deferred is not None
            or any(key in self.jobs.active for key in ("index", "command", "chatgpt"))
        )

    def unregister_hotkeys(self):
        ctypes.windll.user32.UnregisterHotKey(None, self.hotkey.ID)

    def eventFilter(self, target, event):
        if target is self.pet and event.type() == QEvent.Move:
            self.position_notification_notices()
        return False

    @staticmethod
    def cursor_pair():
        class Point(ctypes.Structure):
            _fields_ = [("x", ctypes.c_long), ("y", ctypes.c_long)]
        physical = Point()
        if not ctypes.windll.user32.GetCursorPos(ctypes.byref(physical)):
            return QCursor.pos(), None
        return QCursor.pos(), physical

    def drop(self, point):
        feet = self.pet.pos() + QPoint(self.pet.width() // 2, 40 * self.pet.scale)
        if self.pet.character in maltese.NAMES:
            targets = [p for p in self.dog_props.values() if p.isVisible() and p.accepts(point, feet)]
            if targets:
                self.enter_dog_yard(min(targets, key=lambda p: (p.geometry().center() - point).manhattanLength()))
                return
        for furniture in (self.wheel, self.tower, self.hammock):
            if furniture.isVisible() and furniture.accepts(point, feet):
                self.jobs.cancel("icon")
                self.jobs.cancel("delivery")
                self.pet.clear_icon()
                self.pet.play(())
                self.pet.set_stage("idle")
                self.pet.set_tower_rest(furniture is self.tower)
                self.pet.wheel_running = furniture is self.wheel
                self.pet.hammock_rest = furniture is self.hammock
                if self.pet.hammock_rest:
                    self.pet.landing_tick = None
                self.wheel.set_running(self.pet.wheel_running, self.pet)
                self.align_pet_to_furniture(furniture)
                self.schedule_random()
                return
        if os.name != "nt" or self.focus_until or self.pet.ghost:
            return
        _, physical = self.cursor_pair()
        if physical is None:
            return

        def probe(cancel):
            row = desktop_icon_at(physical.x, physical.y)
            return (row, point, physical) if row else None

        self.jobs.start("icon", probe)

    def play_dropped_files(self, paths, point):
        for path in paths:
            if path.is_file():
                self.stop_tunnel_trip()
                self.leave_hammock()
                self.record_pet_activity()
                self.jobs.cancel("icon")
                self.leave_dog_yard()
                self.pet.attach_file(self.icon_provider.icon(QFileInfo(str(path))), path.name, point)
                return

    def demo(self):
        self.pet.attach_icon(self.icon_provider.icon(QFileIconProvider.File), tr("데모 문서"), self.pet.geometry())

    def perform(self, actions):
        self.stop_toy_chase()
        self.stop_ball_play()
        self.interrupt_icon_layout()
        if self.pet.wheel_running or self.pet.hammock_rest:
            self.stop_wheel()
            self.leave_hammock()
            self.place()
            if self.chat.isVisible():
                self.position_chat()
        self.record_pet_activity()
        self.daily()
        if 9 in actions:
            self.cfg["snacks"] += 1
            self.cfg["fullness"] = min(100, self.cfg["fullness"] + 15)
        if any(21 <= item <= 30 for item in actions):
            self.cfg["plays"] += 1
            self.cfg["mood"] = min(100, self.cfg["mood"] + 10)
        rewarded = (self.cfg["snacks"] >= 1 and self.cfg["plays"] >= 2
                    and self.cfg["reward_day"] != self.cfg["date"])
        if rewarded:
            self.cfg["hat"] = True
            self.cfg["reward_day"] = self.cfg["date"]
            actions += (40,)
            self.chat.card(tr("일일 미션 완료"), tr("모자 보상을 받았어요."))
        self.pet.play(actions, reward_hat=rewarded)
        self.save()

    def daily(self):
        today = date.today().isoformat()
        if self.cfg["date"] != today:
            self.cfg.update(date=today, snacks=0, plays=0)

    def apply_ui_font(self):
        family = i18n.ui_family(QFontDatabase.families())
        self.app.setFont(QFont(family, 10))
        style = STYLE.replace("@ASSET_UI@", (PROJECT / "moru/assets/ui").as_posix())
        self.app.setStyleSheet(style.replace("@UI_FONT@", family))

    def settings(self):
        self.stop_tunnel_trip()
        self.record_pet_activity()
        dialog = QDialog(self.chat)
        dialog.setWindowTitle(tr("모루 설정"))
        available = self.pet.screen().availableGeometry()
        dialog.resize(min(640, available.width() - 40), min(870, available.height() - 85))
        outer = QVBoxLayout(dialog)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        body = QWidget()
        scroll.setWidget(body)
        outer.addWidget(scroll)
        layout = QVBoxLayout(body)
        layout.setContentsMargins(18, 14, 18, 16)
        layout.setSpacing(13)
        checks = {}

        def add_check(form, key, name):
            widget = QCheckBox(name)
            widget.setChecked(self.cfg[key])
            checks[key] = widget
            form.addRow(widget)

        pet = QGroupBox(tr("캐릭터"))
        pet_form = QFormLayout(pet)
        language = QComboBox(objectName="uiLanguage")
        for key, name in i18n.LANGUAGES.items():
            language.addItem(name, key)
        language.setCurrentIndex(language.findData(self.cfg["language"]))
        pet_form.addRow(tr("표시 언어"), language)
        character = QComboBox(objectName="petCharacter")
        character.setIconSize(QSize(44, 38))
        character.addItem(QIcon(self.pet.motions["idle"][0]), tr("모루"), "moru")
        for key, name in maltese.NAMES.items():
            character.addItem(QIcon(maltese.sheet(0, key).copy(0, 0, 128, 112)), tr(name), key)
        character.setCurrentIndex(character.findData(self.pet.character))
        pet_form.addRow(tr("캐릭터 선택"), character)
        add_check(pet_form, "top", tr("다른 창 위에 캐릭터 표시"))
        add_check(pet_form, "random_actions", tr("30초 동안 쉬면 산책과 무작위 행동"))
        size = QComboBox(objectName="petSize")
        for scale, title in ((2, tr("아주 작게")), (3, tr("작게")), (4, tr("보통")), (5, tr("크게")), (6, tr("아주 크게"))):
            size.addItem(title, scale)
        size.setCurrentIndex(size.findData(self.cfg["size"]))
        pet_form.addRow(tr("캐릭터 크기"), size)
        pet_form.addRow(button(tr("음악 감상 설정"), lambda: self.music.edit(parent=dialog)))
        layout.addWidget(pet)

        conversation = QGroupBox(tr("답변 읽기"))
        conversation_form = QFormLayout(conversation)
        conversation_form.setRowWrapPolicy(QFormLayout.WrapLongRows)
        add_check(conversation_form, "speak", tr("모루 답변을 소리 내어 읽기"))
        voice_style = QComboBox(objectName="voiceStyle")
        for key, (name, _) in SPEECH_STYLES.items():
            voice_style.addItem(tr(name), key)
        voice_style.setCurrentIndex(max(0, voice_style.findData(self.cfg["speak_style"])))
        conversation_form.addRow(tr("목소리"), voice_style)
        volume = QSpinBox(minimum=0, maximum=100, value=self.cfg["volume"], suffix="%")
        volume.setEnabled(checks["speak"].isChecked())
        checks["speak"].toggled.connect(volume.setEnabled)
        rate = QSpinBox(minimum=-50, maximum=50, value=self.cfg["speak_rate"], suffix="%")
        rate.setEnabled(checks["speak"].isChecked())
        checks["speak"].toggled.connect(rate.setEnabled)
        conversation_form.addRow(tr("읽기 볼륨"), volume)
        conversation_form.addRow(tr("읽기 속도 조정"), rate)

        def preview_speech():
            if self.speech:
                self.speech.stop()
            speech = self.make_speech(dialog, volume.value(), rate.value(), voice_style.currentData())
            if speech:
                old = getattr(dialog, "speech_preview", None)
                if old:
                    old.stop()
                    old.deleteLater()
                dialog.speech_preview = speech
                description = tr(speech.name) if isinstance(speech, NaturalSpeech) else tr("Windows 한국어 음성") + " · " + speech.voice().name()
                voice_status.setText(description)
                speech.say(SPEECH_SAMPLE)
            else:
                voice_status.setText(tr("설치된 한국어 읽기 음성이 없어요."))

        voice_status = label("", "sub")
        voice_status.setWordWrap(True)

        def download_natural():
            model = self.natural_model()
            parent = QFileDialog.getExistingDirectory(dialog, tr("한국어 음성 팩 저장 위치 · 약 400 MB"), str(model.parent))
            if not parent:
                return
            model = Path(parent) / NATURAL_PACK_NAME
            self.jobs.start("natural-pack", lambda cancel, progress: install_natural_pack(model, cancel, progress),
                            with_progress=True)
            update_voice_status(tr("자연스러운 한국어 음성 팩을 준비하고 있어요."))

        install_button = button(tr("읽기 음성 팩 설치 · 약 400 MB"), download_natural)

        def update_voice_status(message=""):
            ready = natural_pack_ready(self.natural_model())
            missing = voice_style.currentData() == "natural" and not ready
            install_button.setVisible(missing)
            install_button.setEnabled("natural-pack" not in self.jobs.active)
            voice_status.setText(message or (
                tr("설치 후 인터넷 없이 읽어 줘요. ") + f'<a href="{NATURAL_MODEL_URL}">' + tr("음성 팩 라이선스") + '</a>'
                if missing else ""
            ))

        voice_status.setTextFormat(Qt.RichText)
        voice_status.setOpenExternalLinks(True)
        voice_style.currentIndexChanged.connect(lambda: update_voice_status())
        self.natural_settings_refresh = update_voice_status
        conversation_form.addRow(button(tr("음성 미리 듣기"), preview_speech, "previewSpeech"))
        conversation_form.addRow(install_button, voice_status)
        update_voice_status()
        layout.addWidget(conversation)

        account = QGroupBox(tr("AI 구독 계정"))
        account_form = QFormLayout(account)
        account_form.setRowWrapPolicy(QFormLayout.WrapLongRows)
        account_status = label("", "sub")

        def accounts():
            self.chatgpt_settings(dialog)
            update_account()

        def update_account():
            account_status.setText(self.chatgpt_status())
        update_account()
        account_form.addRow(account_status, button(tr("계정 관리"), accounts, "chatgptSettings"))
        account_form.addRow(label(tr("계정 연결 없이 파일명으로 내 PC를 검색해요."), "sub"))
        layout.addWidget(account)

        more = QGroupBox(tr("기타"))
        more_form = QFormLayout(more)
        add_check(more_form, "examples", tr("파일 검색에 예제 파일 포함"))
        shortcuts = dict(self.cfg["shortcuts"])

        def edit_shortcuts():
            existing = "\n".join(f"{key} = {value}" for key, value in shortcuts.items())
            entries, accepted = QInputDialog.getMultiLineText(dialog, tr("대화 단축어"), tr("한 줄에 하나씩 입력해 주세요. 예를 들어 내 인사 = 손 흔들기"), existing)
            if accepted:
                shortcuts.clear()
                for entry in entries.splitlines():
                    key, separator, value = entry.partition("=")
                    if separator and key.strip() and value.strip():
                        shortcuts[key.strip()] = value.strip()

        more_form.addRow(button(tr("대화 단축어"), edit_shortcuts))
        add_check(more_form, "download_alerts", tr("다운로드 마중"))
        checks["download_alerts"].setToolTip(tr("Windows 다운로드 폴더에 새 파일이 생기면 알려줘요."))
        more_form.addRow(button(tr("알림 마중 · 모루 알람"), lambda: self.notification_settings(dialog)))
        layout.addWidget(more)
        controls = QHBoxLayout()
        controls.addStretch(1)
        controls.addWidget(button(tr("닫기"), dialog.reject))
        controls.addWidget(button(tr("저장"), dialog.accept, "send"))
        outer.addLayout(controls)
        accepted = dialog.exec() == QDialog.Accepted
        self.natural_settings_refresh = None
        preview = getattr(dialog, "speech_preview", None)
        if preview:
            preview.stop()
        if not accepted:
            return
        reindex = self.cfg["examples"] != checks["examples"].isChecked()
        downloads_changed = self.cfg["download_alerts"] != checks["download_alerts"].isChecked()
        self.cfg.update({key: widget.isChecked() for key, widget in checks.items()})
        old_language = self.cfg["language"]
        self.cfg["language"] = language.currentData()
        i18n.use(self.cfg["language"])
        self.change_character(character.currentData())
        if old_language != i18n.language:
            self.apply_ui_font()
            i18n.refresh(self, old_language)
        self.cfg.update(size=size.currentData(), volume=volume.value(), speak_rate=rate.value(),
                        speak_style=voice_style.currentData(),
                        shortcuts=shortcuts)
        if reindex and not self.cfg["examples"] and self.current and self.current.path.is_relative_to(EXAMPLES):
            self.set_current(None)
        self.save()
        if downloads_changed:
            self.configure_downloads()
        self.record_pet_activity()
        screen = self.app.screenAt(self.pet.geometry().center()) or self.app.primaryScreen()
        self.pet.apply_window(self.cfg["size"], self.cfg["top"])
        self.stop_ball_play()
        for furniture in (self.tower, self.wheel, self.hammock, self.toy, self.ball):
            shown, position = furniture.isVisible(), furniture.pos()
            furniture.configure(self.pet.scale, self.cfg["top"])
            if shown:
                self.position_furniture(furniture, position)
                furniture.show()
        for number, prop in self.dog_props.items():
            position = prop.pos()
            prop.configure(self.pet.scale, self.cfg["top"])
            if self.dog_yard[number].isChecked():
                self.position_furniture(prop, position)
                if self.pet.yard != number:
                    prop.show()
        tunnel_shown, tunnel_position = self.tunnel.isVisible(), self.tunnel.pos()
        self.tunnel.configure(self.pet.scale, self.cfg["top"])
        if tunnel_shown:
            self.position_tunnel(tunnel_position)
            self.tunnel.show()
        in_use = self.furniture_in_use()
        if in_use:
            self.align_pet_to_furniture(in_use)
        else:
            self.keep_pet_on_screen(self.pet.pos(), screen)
        if self.chat.isVisible():
            self.position_chat()
        self.refresh_speech()
        if reindex:
            self.jobs.cancel("index")
            self.docs = {path: doc for path, doc in self.docs.items()
                         if self.cfg["examples"] or not path.is_relative_to(EXAMPLES)}
            self.reindex()

    def chatgpt_settings(self, parent):
        dialog = QDialog(parent)
        dialog.setWindowTitle(tr("AI 구독 계정"))
        dialog.resize(475, 320)
        form = QFormLayout(dialog)
        form.addRow(label(tr("로그인과 구독 사용 승인을 마친 뒤 연결 테스트를 눌러 보세요. 대화창 상단에서 ChatGPT 대화를 선택하고 질문을 입력하세요.")))
        status = label("", "status")
        accounts, models = QComboBox(), QComboBox()
        form.addRow(tr("계정"), accounts)
        form.addRow(tr("모델"), models)
        form.addRow(status)
        usage = label('<a href="https://chatgpt.com/settings/usage">' + tr("ChatGPT 구독 사용량 확인") + '</a>')
        usage.setTextFormat(Qt.RichText)
        usage.setOpenExternalLinks(True)
        form.addRow(usage)
        for name, note, url in (
            ("Gemini", tr("Google AI Ultra 연동은 Google의 참여 앱에서 지원해요."),
             "https://aistudio.google.com/docs/google-ai-plan-in-other-apps"),
            ("Claude", tr("Claude 구독 로그인은 Anthropic 공식 앱에서 사용할 수 있어요."),
             "https://claude.ai/"),
        ):
            details = QHBoxLayout()
            details.addWidget(label(note, "sub"), 1)
            details.addWidget(button(tr("공식 안내") if name == "Gemini" else tr("Claude 열기"),
                                     lambda checked=False, url=url: QDesktopServices.openUrl(QUrl(url))))
            form.addRow(name, details)

        def load_accounts():
            accounts.clear()
            accounts.addItem(tr("새 ChatGPT 계정"), "")
            for key, name in self.subscription.accounts():
                accounts.addItem(name, key)
            accounts.setCurrentIndex(max(0, accounts.findData(self.subscription.active)))

        def set_busy(busy):
            for widget in (accounts, models, sign_in):
                widget.setEnabled(not busy)
            sign_out.setEnabled(not busy and bool(self.subscription.active))
            probe.setEnabled(not busy and self.subscription.connected() and models.count() > 0)

        def load_models():
            models.clear()
            if self.subscription.connected():
                status.setText(tr("구독에서 사용할 수 있는 모델을 불러오는 중이에요…"))
                set_busy(True)
                account = self.subscription.active
                self.jobs.start("chatgpt-models", lambda cancel: self.subscription.models(account, cancel))
            else:
                status.setText(tr("로그인됨 · 구독 사용 승인 필요. 저장된 계정으로 다시 로그인해 승인해 주세요.")
                               if self.subscription.active else tr("이 PC에 저장된 ChatGPT 연결이 없어요."))
                set_busy(False)

        def choose_model(index):
            slug = models.itemData(index)
            if slug and self.subscription.connected():
                self.cfg["chatgpt_models"][self.subscription.active] = slug
                self.save()

        def begin(signing_out=False):
            self.jobs.cancel("chatgpt")
            self.chatgpt_pending = None
            self.chatgpt_history.clear()
            status.setText(tr("연결을 해제하고 있어요…") if signing_out else tr("열린 브라우저에서 로그인과 구독 사용 승인을 마쳐 주세요."))
            set_busy(True)
            if signing_out:
                self.jobs.start("chatgpt-account", self.subscription.disconnect)
                return
            if not self.cfg["chatgpt_host"]:
                self.cfg["chatgpt_host"] = "urn:uuid:" + str(uuid.uuid4())
                self.save()
            host, account = self.cfg["chatgpt_host"], accounts.currentData()
            self.jobs.start("chatgpt-account", lambda cancel: self.subscription.connect(host, account, cancel))

        def test_connection():
            account = self.subscription.active
            model = models.currentData()
            if not account or not model:
                return
            status.setText(tr("선택한 모델에 확인 문장을 보내는 중이에요…"))
            set_busy(True)
            turns = [{"role": "user", "content": tr("한국어로 ‘연결 확인’이라고 답해 줘.")}]
            self.jobs.start("chatgpt-probe", lambda cancel: self.subscription.answer(account, model, turns, cancel))

        def finished(channel, value, error):
            set_busy(False)
            if error:
                status.setText(str(error) if isinstance(error, ChatGPTError) else tr("ChatGPT 연결 요청을 완료하지 못했어요."))
            elif channel == "chatgpt-probe":
                status.setText(value.notice or tr("선택한 ChatGPT 모델의 실제 답변을 확인했어요."))
                if not value.notice:
                    self.chat.mode.setCurrentIndex(self.chat.mode.findData("chatgpt"))
            elif channel == "chatgpt-account":
                load_accounts()
                load_models()
                if value is False:
                    status.setText(tr("이 PC에서 연결을 해제했어요. ChatGPT 설정에서 연결 해제를 확인해 주세요."))
            else:
                saved = self.cfg["chatgpt_models"].get(self.subscription.active)
                models.blockSignals(True)
                for slug, name in value:
                    models.addItem(name, slug)
                models.setCurrentIndex(max(0, models.findData(saved)))
                models.blockSignals(False)
                choose_model(models.currentIndex())
                set_busy(False)
                status.setText(tr("로그인과 모델 목록을 확인했어요. 연결 테스트로 실제 답변을 확인할 수 있어요."))

        sign_in = button(tr("ChatGPT로 계속하기"), begin, "chatgptConnect")
        sign_out = button(tr("연결 해제"), lambda: begin(True))
        probe = button(tr("연결 테스트"), test_connection, "chatgptProbe")
        form.addRow(probe)
        form.addRow(sign_in, sign_out)
        models.currentIndexChanged.connect(choose_model)
        self.chatgpt_settings_refresh = finished
        load_accounts()
        if "chatgpt-account" in self.jobs.active or "chatgpt-probe" in self.jobs.active:
            status.setText(tr("선택한 모델의 답변을 확인하고 있어요…") if "chatgpt-probe" in self.jobs.active
                           else tr("브라우저에서 ChatGPT 계정 연결을 마쳐 주세요."))
            set_busy(True)
        else:
            load_models()
        dialog.exec()
        self.chatgpt_settings_refresh = None
        self.jobs.cancel("chatgpt-models")

    def focus(self):
        dialog = QDialog(self.chat)
        dialog.setWindowTitle(tr("집중 타이머"))
        form = QFormLayout(dialog)
        if self.focus_until:
            remaining = label(self.chat.focus_clock.text(), "status")
            form.addRow(remaining)
            refresh = QTimer(dialog, interval=250, timeout=lambda: remaining.setText(
                self.chat.focus_clock.text() or tr("집중 시간이 끝났어요.")))
            refresh.start()
            form.addRow(button(tr("타이머 중지"), dialog.accept), button(tr("닫기"), dialog.reject))
            if dialog.exec() == QDialog.Accepted and self.focus_until:
                self.finish_focus(completed=False)
            return
        seconds = max(1, min(359999, self.cfg["focus_seconds"]))
        hours, remainder = divmod(seconds, 3600)
        minutes, seconds = divmod(remainder, 60)
        inputs = []
        duration = QHBoxLayout()
        for name, maximum, value in ((tr("시"), 99, hours), (tr("분"), 59, minutes), (tr("초"), 59, seconds)):
            field = QSpinBox(minimum=0, maximum=maximum, value=value, suffix=f" {name}")
            field.setAccessibleName(name)
            field.setObjectName(f"focus{len(inputs)}")
            duration.addWidget(field)
            inputs.append(field)
        form.addRow(duration)
        start = button(tr("집중 시작"), dialog.accept, "focusStart")
        form.addRow(start, button(tr("닫기"), dialog.reject))

        def validate():
            start.setEnabled(any(field.value() for field in inputs))

        for field in inputs:
            field.valueChanged.connect(validate)
        validate()
        if dialog.exec() != QDialog.Accepted:
            return
        hours, minutes, seconds = (field.value() for field in inputs)
        duration_seconds = hours * 3600 + minutes * 60 + seconds
        self.cfg["focus_seconds"] = duration_seconds
        self.save()
        self.stop_tunnel_trip()
        self.record_pet_activity()
        self.focus_until = time.monotonic() + duration_seconds
        self.pet.set_stage("idle")
        self.pet.play((39,))
        self.open_chat()
        self.chat.card(tr("집중 시작"), tr("타이머가 끝날 때까지 조용히 곁에 있겠다냥"))
        self.focus_timer.start()
        self.focus_tick()

    def finish_focus(self, *, completed):
        self.focus_timer.stop()
        self.focus_until = None
        self.chat.focus_clock.hide()
        self.chat.focus_clock.clear()
        self.focus_action.setText(tr("집중 타이머"))
        self.record_pet_activity()
        self.pet.set_stage("idle")
        self.pet.play((40,) if completed else ())
        self.chat.card(tr("집중 완료") if completed else tr("집중 종료"),
                       tr("정해 둔 시간이 끝났다냥") if completed else tr("타이머를 멈췄다냥"))
        if completed and not self.chat.isVisible() and self.tray.supportsMessages():
            self.tray.showMessage(tr("모루"), tr("집중 시간이 끝났다냥"))

    def focus_tick(self):
        if self.focus_until is None:
            return
        remaining = self.focus_until - time.monotonic()
        if remaining <= 0:
            self.finish_focus(completed=True)
            return
        hours, remainder = divmod(int(remaining + 0.999), 3600)
        minutes, seconds = divmod(remainder, 60)
        clock = f"{tr('집중 중')} · {hours:02}:{minutes:02}:{seconds:02}"
        self.chat.focus_clock.setText(clock)
        self.chat.focus_clock.show()
        self.focus_action.setText(clock)

def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Moru")
    controller = Controller(app, demo_icons="--demo-icons" in sys.argv)
    if "--music-preview" in sys.argv:
        QTimer.singleShot(0, lambda: controller.music.edit(True))
    elif "--chat" in sys.argv:
        controller.open_chat()
    return app.exec()

