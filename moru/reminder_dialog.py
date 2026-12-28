from __future__ import annotations

from . import i18n
from .i18n import tr
from dataclasses import replace
from datetime import date, timedelta
from uuid import uuid4

from PySide6.QtCore import QDate, QLocale, QPointF, QRectF, QTime, QTimer, Qt
from PySide6.QtGui import QColor, QFont, QIcon, QPainter, QPen, QTextCharFormat
from PySide6.QtWidgets import (
    QCalendarWidget, QCheckBox, QComboBox, QDateEdit, QDialog, QFormLayout, QFrame, QHBoxLayout,
    QHeaderView, QLabel, QLineEdit, QListWidget, QListWidgetItem, QMessageBox, QPushButton, QSizePolicy,
    QStyleFactory, QTimeEdit, QTreeWidget,
    QToolButton, QTreeWidgetItem, QVBoxLayout,
)

from .reminders import Reminder, countdown, date_label, ordered_reminders, read_reminders

MAX_RANGE_DAYS = 3660


CALENDAR_STYLE = """
QCalendarWidget QAbstractItemView {
    background: #ffffff;
    selection-background-color: #7044ad;
    selection-color: #ffffff;
}
QCalendarWidget QWidget#qt_calendar_navigationbar { background: #f4ebfb; }
QCalendarWidget QToolButton {
    background: transparent; color: #493064; font-weight: 700; border-radius: 6px; padding: 4px 7px;
}
QCalendarWidget QToolButton:hover { background: #e9d8f7; }
QCalendarWidget QToolButton#qt_calendar_prevmonth, QCalendarWidget QToolButton#qt_calendar_nextmonth {
    font-size: 14pt; padding: 0px 8px;
}
"""

MANAGER_STYLE = """
QDialog#reminderManager, QDialog#reminderEditor { background: #fcf8ff; border: 1px solid #e2d0ee; }
QFrame#scheduleHeader {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #482567, stop:.57 #69389b, stop:1 #853d83);
    border-radius: 16px;
}
QLabel#scheduleTitle { color: #ffffff; font-size: 12pt; font-weight: 700; }
QLabel#todayCaption { color: #ffdda6; font-weight: 700; }
QLabel#scheduleTodayDate { color: #ffffff; font-size: 23pt; font-weight: 700; }
QLabel#scheduleTodayMeta { color: #f3e5fb; }
QFrame#nextSchedule { background: #faf0ff; border: 1px solid #eacdf4; border-radius: 12px; }
QLabel#nextCaption { color: #74518d; font-weight: 700; }
QLabel#nextCountdown {
    background: #eedbf8; color: #552b80; font-size: 12pt; font-weight: 700; border-radius: 7px; padding: 3px 8px;
}
QLabel#nextReminder { color: #3f2454; font-size: 11pt; font-weight: 700; }
QLabel#nextScheduleDate { color: #684b79; }
QFrame#schedulePanel { background: #ffffff; border: 1px solid #eddef5; border-radius: 12px; }
QLabel#scheduleSection { color: #4b2f66; font-size: 11pt; font-weight: 700; }
QLabel#calendarLegend, QLabel#reminderEmpty, QLabel#reminderDetail { color: #69457d; }
QLabel#reminderDetail { background: #f8f0fc; border-radius: 7px; padding: 6px 8px; }
QLabel#scheduleSelection, QLabel#editorSelection {
    background: #f3e7fa; color: #59347b; padding: 7px 9px; border-radius: 7px; font-weight: 700;
}
QLabel#editorHint { color: #735887; }
QDialog#reminderManager QPushButton, QDialog#reminderEditor QPushButton {
    background: #f5eafa; color: #60358a; border: 1px solid #ead7f4; border-radius: 8px; padding: 6px 12px;
}
QDialog#reminderManager QPushButton:hover, QDialog#reminderEditor QPushButton:hover { background: #ecdaf6; }
QDialog#reminderManager QPushButton:focus, QDialog#reminderEditor QPushButton:focus { border-color: #8a58b0; }
QDialog#reminderManager QPushButton#reminderAdd, QDialog#reminderEditor QPushButton#send {
    color: #ffffff; border-color: #7442a6; font-weight: 700;
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #7041aa, stop:1 #913c8f);
}
QDialog#reminderManager QPushButton#reminderAdd:hover, QDialog#reminderEditor QPushButton#send:hover { background: #653493; }
QDialog#reminderManager QPushButton#reminderAdd:focus, QDialog#reminderEditor QPushButton#send:focus { border-color: #f7ce8e; }
QDialog#reminderManager QPushButton#reminderDelete { background: #fff0f5; color: #93375e; border-color: #f3d5e4; }
QDialog#reminderManager QPushButton#reminderDelete:hover { background: #f9dfea; }
QDialog#reminderManager QPushButton:disabled { background: #f6f2f7; color: #7d6f85; border-color: #eee6f0; }
QDialog#reminderEditor QPushButton#send:disabled, QDialog#reminderEditor QPushButton:disabled {
    background: #f6f2f7; color: #7d6f85; border-color: #eee6f0;
}
QDialog#reminderManager QPushButton#scheduleClose, QDialog#reminderEditor QPushButton#scheduleClose {
    background: #824a9d; border-color: #ad74bf; color: #ffffff; padding: 1px; font-size: 14pt; font-weight: 700;
}
QDialog#reminderManager QPushButton#scheduleClose:hover, QDialog#reminderEditor QPushButton#scheduleClose:hover { background: #985ba9; }
QDialog#reminderManager QComboBox, QDialog#reminderEditor QComboBox { border-color: #e9d9f0; }
QListWidget#batchDates {
    background: #fcf8ff; color: #4a3260; border: 1px solid #eddef5; border-radius: 7px; padding: 2px;
}
QListWidget#batchDates::item { padding: 3px 5px; }
QListWidget#batchDates::item:selected { background: #ead9f7; color: #462664; }
QTreeWidget#reminderList {
    background: #ffffff; alternate-background-color: #faf5fc; color: #312442;
    border: 1px solid #ecdff4; border-radius: 8px; outline: none;
}
QTreeWidget#reminderList::item { height: 34px; }
QTreeWidget#reminderList::item:selected { background: #ecdff8; color: #43265f; }
QTreeWidget#reminderList QHeaderView::section {
    background: #f5eafb; color: #58386f; padding: 7px; border: none;
    border-bottom: 1px solid #ecdff4; font-weight: 700;
}
"""


def style_calendar(calendar):
    calendar.setLocale(i18n.locale())
    calendar.setFirstDayOfWeek(Qt.Sunday)
    calendar.setVerticalHeaderFormat(QCalendarWidget.NoVerticalHeader)
    calendar.setStyleSheet(CALENDAR_STYLE)
    for name, arrow in (("qt_calendar_prevmonth", "‹"), ("qt_calendar_nextmonth", "›")):
        button = calendar.findChild(QToolButton, name)
        if button:
            button.setIcon(QIcon())
            button.setText(arrow)


def schedule_panel():
    panel = QFrame(objectName="schedulePanel")
    layout = QVBoxLayout(panel)
    layout.setContentsMargins(12, 10, 12, 10)
    layout.setSpacing(8)
    return panel, layout


def full_date(day):
    return i18n.calendar_date(day, year=True)


def paint_chosen_date(painter, rect, day):
    painter.save()
    painter.setRenderHint(QPainter.Antialiasing)
    painter.setPen(Qt.NoPen)
    painter.setBrush(QColor("#7444a8"))
    painter.drawRoundedRect(QRectF(rect.adjusted(3, 2, -3, -2)), 5, 5)
    font = painter.font()
    font.setBold(True)
    painter.setFont(font)
    painter.setPen(QColor("#ffffff"))
    painter.drawText(rect, Qt.AlignCenter, str(day.day()))
    painter.restore()


class ScheduleHeader(QFrame):
    """Paint the schedule banner and let its unused space move the native window."""

    def __init__(self, parent):
        super().__init__(parent, objectName="scheduleHeader")
        self.grab_offset = None

    def paintEvent(self, event):
        super().paintEvent(event)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        middle = min(self.height() * .58, 56)
        for x, y, radius, color in (
            (23, 35, 4, "#ffde9b"), (39, 29, 2, "#ffe7b7"),
            (self.width() * .45, middle, 7, "#e4b7ef"),
            (self.width() * .45 + 16, middle - 14, 3, "#f5d39e"),
            (self.width() * .45 + 26, middle + 11, 2, "#e4b7ef"), (self.width() - 87, 26, 3, "#f5d39e"),
        ):
            pen = QPen(QColor(color))
            pen.setWidthF(1.5)
            pen.setCapStyle(Qt.RoundCap)
            painter.setPen(pen)
            painter.drawLine(QPointF(x - radius, y), QPointF(x + radius, y))
            painter.drawLine(QPointF(x, y - radius), QPointF(x, y + radius))

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            handle = self.window().windowHandle()
            if handle is None or not handle.startSystemMove():
                self.grab_offset = event.globalPosition().toPoint() - self.window().pos()
            event.accept()
            return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self.grab_offset is not None and event.buttons() & Qt.LeftButton:
            self.window().move(event.globalPosition().toPoint() - self.grab_offset)
            event.accept()
            return
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        self.grab_offset = None
        super().mouseReleaseEvent(event)

    def add_title(self, layout, text, dismiss, accessible_name):
        bar = QHBoxLayout()
        bar.addSpacing(25)
        title = QLabel(text, objectName="scheduleTitle")
        title.setAttribute(Qt.WA_TransparentForMouseEvents)
        bar.addWidget(title)
        bar.addStretch()
        close = QPushButton("×", objectName="scheduleClose", clicked=dismiss)
        close.setAccessibleName(accessible_name)
        close.setToolTip(accessible_name)
        close.setFixedSize(30, 30)
        bar.addWidget(close)
        layout.addLayout(bar)


class ScheduleCalendar(QCalendarWidget):
    def __init__(self):
        super().__init__(objectName="reminderCalendar")
        self.marked_days = set()

    def paintCell(self, painter, rect, day):
        if day == self.selectedDate():
            paint_chosen_date(painter, rect, day)
        else:
            super().paintCell(painter, rect, day)
        if day.toPython() in self.marked_days:
            painter.save()
            painter.setRenderHint(QPainter.Antialiasing)
            painter.setPen(Qt.NoPen)
            painter.setBrush(QColor("#eecaff" if day == self.selectedDate() else "#8952ae"))
            painter.drawEllipse(QPointF(rect.center().x() + 12, rect.bottom() - 5), 2, 2)
            painter.restore()


class DateSelectionCalendar(QCalendarWidget):
    def __init__(self, selected, *, name="editorCalendar"):
        super().__init__(objectName=name)
        self.multiple = False
        self.days = set()
        self.setDateRange(QDate(1900, 1, 1), QDate(9998, 12, 31))
        self.setSelectedDate(QDate(selected))
        style_calendar(self)

    def paintCell(self, painter, rect, day):
        if (self.multiple and day.toPython() in self.days) or (not self.multiple and day == self.selectedDate()):
            paint_chosen_date(painter, rect, day)
            return
        if not self.multiple:
            super().paintCell(painter, rect, day)
            return
        is_today = day == QDate.currentDate()
        painter.save()
        painter.setRenderHint(QPainter.Antialiasing)
        if is_today:
            painter.setPen(Qt.NoPen)
            painter.setBrush(QColor("#fbe5f1"))
            painter.drawRoundedRect(QRectF(rect.adjusted(3, 2, -3, -2)), 5, 5)
        if day.month() != self.monthShown() or not self.minimumDate() <= day <= self.maximumDate():
            color = "#796986"
        elif is_today or day.dayOfWeek() in (6, 7):
            color = "#92355e"
        else:
            color = "#3b2d4f"
        painter.setPen(QColor(color))
        font = painter.font()
        font.setBold(is_today)
        painter.setFont(font)
        painter.drawText(rect, Qt.AlignCenter, str(day.day()))
        painter.restore()


class ReminderEditor(QDialog):
    def __init__(self, parent, day, reminder=None):
        super().__init__(parent)
        editing = reminder is not None
        caption = tr("일정 수정") if editing else tr("새 일정")
        reminder = reminder or Reminder("", day)
        self.setWindowTitle(caption)
        self.setObjectName("reminderEditor")
        self.setWindowFlag(Qt.FramelessWindowHint)
        self.setSizeGripEnabled(True)
        self.setStyleSheet(MANAGER_STYLE)
        self.resize(748, 525)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(12, 12, 12, 13)
        outer.setSpacing(10)
        header = ScheduleHeader(self)
        banner = QVBoxLayout(header)
        banner.setContentsMargins(17, 11, 14, 14)
        header.add_title(banner, caption, self.reject, tr("일정 입력 닫기"))
        outer.addWidget(header)
        fields, left = schedule_panel()
        left.addWidget(QLabel(tr("일정 정보"), objectName="scheduleSection"))
        self.form = form = QFormLayout()
        form.setVerticalSpacing(10)
        left.addLayout(form)
        self.title = QLineEdit(reminder.title, objectName="reminderTitle")
        self.title.setMaxLength(80)
        self.title.setPlaceholderText(tr("예. 결혼기념일"))
        form.addRow(tr("일정 이름"), self.title)
        self.day = QDateEdit(QDate(reminder.first_day), calendarPopup=True, objectName="reminderDate")
        self.day.setDisplayFormat(tr("yyyy년 MM월 dd일"))
        self.day.setDateRange(QDate(1900, 1, 1), QDate(9998, 12, 31))
        self.day.setCalendarWidget(DateSelectionCalendar(reminder.first_day, name="editorDatePopup"))
        form.addRow(tr("날짜"), self.day)
        self.yearly = QCheckBox(tr("같은 날짜에 매년 반복"), objectName="reminderYearly")
        # The Windows dark indicator can disappear against the editor's light form.
        indicator_style = QStyleFactory.create("Fusion")
        indicator_style.setParent(self.yearly)
        self.yearly.setStyle(indicator_style)
        self.yearly.setChecked(reminder.yearly)
        form.addRow(self.yearly)
        self.advance = QComboBox(objectName="reminderLead")
        for name, offset in ((tr("알림 끄기"), None), (tr("당일"), 0), (tr("하루 전과 당일"), 1),
                             (tr("3일 전과 당일"), 3), (tr("7일 전과 당일"), 7), (tr("30일 전과 당일"), 30)):
            self.advance.addItem(name, offset)
        if self.advance.findData(reminder.ahead) < 0:
            self.advance.addItem(tr("{n}일 전과 당일").format(n=reminder.ahead), reminder.ahead)
        self.advance.setCurrentIndex(self.advance.findData(reminder.ahead))
        form.addRow(tr("알림"), self.advance)
        self.at = QTimeEdit(QTime(reminder.at), objectName="reminderTime")
        self.at.setDisplayFormat("HH:mm")
        self.at.setEnabled(self.advance.currentData() is not None)
        self.advance.currentIndexChanged.connect(lambda: self.at.setEnabled(self.advance.currentData() is not None))
        form.addRow(tr("알림 시각"), self.at)
        self.batch_dates = QListWidget(objectName="batchDates")
        self.batch_started = False
        self.manual_days = set()
        self.range_days = set()
        self.range_start = None
        self.range_end = None
        self.range_warning = ""
        self.shown_batch = ()
        self.batch_dates.setAccessibleName(tr("선택한 날짜 목록"))
        self.batch_dates.setMinimumHeight(70)
        self.batch_dates.setMaximumHeight(120)
        self.batch_dates.itemClicked.connect(self.jump_to_picked_day)
        left.addWidget(self.batch_dates)
        left.addStretch()

        date_panel, right = schedule_panel()
        picker_bar = QHBoxLayout()
        picker_bar.addWidget(QLabel(tr("날짜 선택"), objectName="scheduleSection"))
        picker_bar.addStretch()
        self.mode = QComboBox(objectName="editorDateMode")
        self.mode.setAccessibleName(tr("날짜 선택 방식"))
        self.mode.addItems([tr("하루"), tr("여러 날짜")])
        self.mode.setVisible(not editing)
        picker_bar.addWidget(self.mode)
        right.addLayout(picker_bar)
        self.selection_method = QComboBox(objectName="editorSelectionMethod")
        self.selection_method.setAccessibleName(tr("여러 날짜 선택 방법"))
        self.selection_method.addItem(tr("날짜 하나씩 선택"), "days")
        self.selection_method.addItem(tr("기간 선택 · 시작일과 종료일"), "range")
        right.addWidget(self.selection_method)
        self.calendar = DateSelectionCalendar(reminder.first_day)
        self.calendar.setAccessibleName(tr("일정을 등록할 날짜"))
        right.addWidget(self.calendar, 1)
        self.selection = QLabel(objectName="editorSelection")
        self.selection.setWordWrap(True)
        right.addWidget(self.selection)
        tools = QHBoxLayout()
        self.hint = QLabel(objectName="editorHint")
        self.hint.setWordWrap(True)
        tools.addWidget(self.hint, 1)
        self.clear = QPushButton(tr("초기화"), objectName="clearDates", clicked=self.clear_dates)
        self.clear.setAccessibleName(tr("선택한 날짜 초기화"))
        tools.addWidget(self.clear)
        right.addLayout(tools)
        body = QHBoxLayout()
        body.setSpacing(11)
        body.addWidget(fields, 1)
        body.addWidget(date_panel, 1)
        outer.addLayout(body, 1)

        controls = QHBoxLayout()
        controls.addStretch()
        controls.addWidget(QPushButton(tr("취소"), objectName="editorCancel", clicked=self.reject))
        self.save = QPushButton(tr("저장"), objectName="send", clicked=self.accept)
        self.save.setMinimumWidth(104)
        self.save.setDefault(True)
        controls.addWidget(self.save)
        outer.addLayout(controls)
        self.mode.currentIndexChanged.connect(self.mode_changed)
        self.selection_method.currentIndexChanged.connect(self.selection_method_changed)
        self.day.dateChanged.connect(self.calendar.setSelectedDate)
        self.calendar.selectionChanged.connect(self.focus_day)
        self.calendar.clicked.connect(self.toggle_date)
        self.yearly.toggled.connect(self.refresh_selection)
        self.title.textChanged.connect(self.update_save)
        self.mode_changed()
        self.title.setFocus()
        self.title.selectAll()

    def mode_changed(self):
        multiple = self.mode.currentIndex() == 1
        if multiple and not self.batch_started:
            self.batch_started = True
            self.manual_days.add(self.day.date().toPython())
        elif not multiple and self.calendar.multiple and self.calendar.days:
            selected = self.calendar.selectedDate().toPython()
            picked = selected if selected in self.calendar.days else min(self.calendar.days)
            self.calendar.setSelectedDate(QDate(picked))
            self.day.setDate(QDate(picked))
        elif not multiple and self.calendar.multiple:
            self.day.setDate(self.calendar.selectedDate())
        self.calendar.multiple = multiple
        self.form.setRowVisible(self.day, not multiple)
        self.batch_dates.setVisible(multiple)
        self.clear.setVisible(multiple)
        self.selection_method.setVisible(multiple)
        self.selection_method_changed()

    def selection_method_changed(self):
        self.calendar.days = self.range_days if self.is_range() else self.manual_days
        self.refresh_selection()

    def is_range(self):
        return self.calendar.multiple and self.selection_method.currentData() == "range"

    def focus_day(self):
        if not self.calendar.multiple:
            self.day.setDate(self.calendar.selectedDate())
        self.refresh_selection()

    def toggle_date(self, day):
        if self.calendar.multiple:
            picked = day.toPython()
            if self.is_range():
                self.select_range_date(picked)
            elif picked in self.manual_days:
                self.manual_days.remove(picked)
            else:
                self.manual_days.add(picked)
            self.refresh_selection()

    def select_range_date(self, picked):
        self.range_warning = ""
        if self.range_start is None or self.range_end is not None:
            self.range_start, self.range_end = picked, None
            self.range_days.clear()
            self.range_days.add(picked)
            return
        start, end = sorted((self.range_start, picked))
        count = (end - start).days + 1
        if count > MAX_RANGE_DAYS:
            self.range_warning = tr("한 번에 {n}일까지 선택할 수 있어요. 종료일을 다시 골라 주세요.").format(n=f"{MAX_RANGE_DAYS:,}")
            return
        self.range_start, self.range_end = start, end
        self.range_days.update(start + timedelta(days=offset) for offset in range(count))

    def clear_dates(self):
        if self.is_range():
            self.range_start = self.range_end = None
            self.range_warning = ""
        self.calendar.days.clear()
        self.refresh_selection()

    def jump_to_picked_day(self, item):
        self.calendar.setSelectedDate(QDate(item.data(Qt.UserRole)))

    def picked_days(self):
        if not self.calendar.multiple:
            return [self.day.date().toPython()]
        if self.is_range() and self.range_end is None:
            return []
        days = sorted(self.calendar.days)
        if not self.yearly.isChecked():
            return days
        recurring = {}
        for day in days:
            recurring.setdefault((day.month, day.day), day)
        return list(recurring.values())

    def refresh_selection(self):
        selected = self.calendar.selectedDate().toPython()
        multiple = self.calendar.multiple
        complete_range = self.is_range() and self.range_end is not None
        self.selection.setMinimumHeight(51 if complete_range else 0)
        if self.is_range():
            if complete_range:
                heading = f"{tr('기간 시작')}  ·  {full_date(self.range_start)}\n{tr('기간 종료')}  ·  {full_date(self.range_end)}"
            elif self.range_start is not None:
                heading = f"{tr('시작일')}  ·  {full_date(self.range_start)}"
            else:
                heading = tr("기간을 선택해 주세요")
        else:
            heading = f"{tr('보고 있는 날짜') if multiple else tr('선택한 날짜')}  ·  {full_date(selected)}"
        self.selection.setText(heading)
        self.calendar.updateCells()
        if multiple:
            days = self.picked_days()
            chosen = tuple(sorted(self.calendar.days))
            if chosen != self.shown_batch:
                self.shown_batch = chosen
                self.batch_dates.clear()
                for day in chosen:
                    item = QListWidgetItem(full_date(day), self.batch_dates)
                    item.setData(Qt.UserRole, day)
            if self.is_range() and self.range_end is None:
                hint = self.range_warning or (tr("종료일을 눌러 주세요.") if self.range_start else tr("시작일을 눌러 주세요."))
            else:
                action = tr("새 기간을 고르려면 날짜를 누르세요") if self.is_range() else tr("다시 누르면 해제")
                amount = tr("{n}일 선택").format(n=len(chosen))
                if len(days) < len(chosen):
                    amount += " · " + tr("같은 월·일을 합쳐 {n}일 저장").format(n=len(days))
                hint = f"{amount} · {action}"
            self.hint.setText(hint)
        else:
            self.hint.clear()
        self.hint.setVisible(multiple)
        self.clear.setEnabled(bool(self.calendar.days))
        self.update_save()

    def update_save(self, *_args):
        count = len(self.picked_days())
        self.save.setEnabled(bool(self.title.text().strip()) and count > 0)
        self.save.setText(tr("{n}일 저장").format(n=count) if self.calendar.multiple and count else tr("저장"))

    def reminders(self):
        return [Reminder(self.title.text().strip(), day, self.yearly.isChecked(),
                         self.advance.currentData(), self.at.time().toPython())
                for day in self.picked_days()]


class ReminderDialog(QDialog):
    def __init__(self, parent, records, changed, *, today=date.today):
        super().__init__(parent)
        self.records = records
        self.changed = changed
        self.today = today
        self.shown_today = today()
        self.setWindowTitle(tr("모루 일정 관리"))
        self.setObjectName("reminderManager")
        self.setWindowFlag(Qt.FramelessWindowHint)
        self.setSizeGripEnabled(True)
        self.resize(842, 525)
        self.setStyleSheet(MANAGER_STYLE)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(12, 12, 12, 13)
        outer.setSpacing(12)
        outer.addWidget(self.make_header())
        body = QHBoxLayout()
        body.setSpacing(12)
        calendar_panel, left = schedule_panel()
        calendar_bar = QHBoxLayout()
        calendar_bar.addWidget(QLabel(tr("달력"), objectName="scheduleSection"))
        calendar_bar.addStretch()
        calendar_bar.addWidget(QPushButton(tr("오늘로 이동"), objectName="reminderToday", clicked=self.go_today))
        left.addLayout(calendar_bar)
        self.calendar = ScheduleCalendar()
        self.calendar.setDateRange(QDate(1900, 1, 1), QDate(9998, 12, 31))
        self.calendar.setSelectedDate(QDate(self.shown_today))
        style_calendar(self.calendar)
        left.addWidget(self.calendar, 1)
        self.selected_heading = QLabel(objectName="scheduleSelection")
        self.selected_heading.setWordWrap(True)
        left.addWidget(self.selected_heading)
        legend = QLabel(objectName="calendarLegend")
        legend.setTextFormat(Qt.RichText)
        legend.setText('<span style="color:#a8436c">●</span> ' + tr("오늘") + '　 <span style="color:#7748a0">●</span> ' + tr("일정 있는 날"))
        left.addWidget(legend)
        body.addWidget(calendar_panel, 1)
        list_panel, right = schedule_panel()
        schedule_bar = QHBoxLayout()
        schedule_bar.addWidget(QLabel(tr("일정 목록"), objectName="scheduleSection"))
        schedule_bar.addStretch()
        add = QPushButton(tr("＋ 새 일정"), objectName="reminderAdd", clicked=self.add)
        add.setAccessibleName(tr("새 일정"))
        schedule_bar.addWidget(add)
        right.addLayout(schedule_bar)
        self.scope = QComboBox(objectName="reminderScope")
        self.scope.addItem(tr("전체 일정"), "all")
        self.scope.addItem(tr("선택한 날짜"), "day")
        right.addWidget(self.scope)
        self.items = QTreeWidget(objectName="reminderList")
        self.items.setHeaderLabels([tr("일정"), tr("날짜"), tr("남은 날")])
        self.items.setRootIsDecorated(False)
        self.items.setUniformRowHeights(True)
        self.items.setAlternatingRowColors(True)
        self.items.header().setStretchLastSection(False)
        self.items.header().setSectionResizeMode(0, QHeaderView.Stretch)
        for section in (1, 2):
            self.items.header().setSectionResizeMode(section, QHeaderView.ResizeToContents)
        right.addWidget(self.items, 1)
        self.empty = QLabel(objectName="reminderEmpty")
        self.empty.setWordWrap(True)
        right.addWidget(self.empty)
        self.detail = QLabel(objectName="reminderDetail")
        self.detail.setWordWrap(True)
        right.addWidget(self.detail)
        buttons = QHBoxLayout()
        buttons.addStretch()
        self.edit = QPushButton(tr("수정"), objectName="reminderEdit", clicked=self.change)
        self.remove = QPushButton(tr("삭제"), objectName="reminderDelete", clicked=self.delete)
        buttons.addWidget(self.edit)
        buttons.addWidget(self.remove)
        right.addLayout(buttons)
        body.addWidget(list_panel, 1)
        outer.addLayout(body, 1)
        self.scope.currentIndexChanged.connect(self.refresh_rows)
        self.calendar.selectionChanged.connect(self.select_day)
        self.calendar.clicked.connect(lambda _day: self.select_day())
        self.calendar.currentPageChanged.connect(self.mark_calendar)
        self.items.itemSelectionChanged.connect(self.refresh_buttons)
        self.items.itemDoubleClicked.connect(lambda _item, _column: self.change())
        self.timer = QTimer(self, interval=15000, timeout=self.refresh_today)
        self.timer.start()
        self.refresh()

    def make_header(self):
        header = ScheduleHeader(self)
        layout = QVBoxLayout(header)
        layout.setContentsMargins(19, 11, 15, 13)
        layout.setSpacing(9)
        header.add_title(layout, tr("모루 일정 관리"), self.accept, tr("일정 관리 닫기"))
        summary = QHBoxLayout()
        summary.setSpacing(17)
        current = QVBoxLayout()
        current.setSpacing(2)
        current.addWidget(QLabel(tr("오늘"), objectName="todayCaption"))
        self.current_date = QLabel(objectName="scheduleTodayDate")
        current.addWidget(self.current_date)
        self.current_meta = QLabel(objectName="scheduleTodayMeta")
        current.addWidget(self.current_meta)
        summary.addLayout(current, 5)
        next_card = QFrame(objectName="nextSchedule")
        upcoming = QVBoxLayout(next_card)
        upcoming.setSpacing(4)
        upcoming.setContentsMargins(13, 8, 13, 9)
        next_top = QHBoxLayout()
        next_top.addWidget(QLabel(tr("다가오는 일정"), objectName="nextCaption"))
        next_top.addStretch()
        self.next_badge = QLabel(objectName="nextCountdown")
        next_top.addWidget(self.next_badge)
        upcoming.addLayout(next_top)
        self.next_label = QLabel(objectName="nextReminder")
        self.next_label.setTextFormat(Qt.PlainText)
        self.next_label.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)
        upcoming.addWidget(self.next_label)
        self.next_date = QLabel(objectName="nextScheduleDate")
        upcoming.addWidget(self.next_date)
        summary.addWidget(next_card, 4)
        layout.addLayout(summary)
        return header

    def go_today(self):
        self.calendar.setSelectedDate(QDate(self.today()))
        self.select_day()

    def select_day(self):
        if self.scope.currentData() == "day":
            self.refresh_rows()
        else:
            self.scope.setCurrentIndex(1)

    def mark_calendar(self, *_page):
        self.calendar.setDateTextFormat(QDate(), QTextCharFormat())
        mark = QTextCharFormat()
        mark.setFontWeight(QFont.Bold)
        mark.setForeground(QColor("#543877"))
        mark.setBackground(QColor("#ede2f8"))
        month = QDate(self.calendar.yearShown(), self.calendar.monthShown(), 1)
        first = month.addDays(-7).toPython()
        last = month.addMonths(1).addDays(6).toPython()
        marked = set()
        for reminder in read_reminders(self.records).values():
            for year in range(first.year, last.year + 1):
                day = reminder.in_year(year)
                if day is not None and first <= day <= last:
                    marked.add(day)
                    self.calendar.setDateTextFormat(QDate(day), mark)
        self.calendar.marked_days = marked
        today = self.today()
        if first <= today <= last:
            today_mark = QTextCharFormat()
            today_mark.setFontWeight(QFont.Bold)
            today_mark.setForeground(QColor("#942e63"))
            today_mark.setBackground(QColor("#fbe5f1"))
            self.calendar.setDateTextFormat(QDate(today), today_mark)
        self.calendar.updateCells()

    def refresh_rows(self, *_args, selected_key=None):
        previous = selected_key or self.selected_key()
        today = self.today()
        selected = self.calendar.selectedDate().toPython()
        self.selected_heading.setText(f"{tr('선택한 날짜')}  ·  {full_date(selected)}")
        reminders = read_reminders(self.records)
        rows = ordered_reminders(reminders, today)
        if self.scope.currentData() == "day":
            rows = [(key, item, selected) for key, item in reminders.items()
                    if item.in_year(selected.year) == selected]
            rows.sort(key=lambda row: row[1].title.casefold())
        self.items.clear()
        for key, reminder, target in rows:
            formatted_day = target.isoformat()
            item = QTreeWidgetItem([reminder.title, formatted_day, countdown(target, today)])
            item.setData(0, Qt.UserRole, key)
            tooltip = reminder.title + (" · " + tr("매년 반복") if reminder.yearly else "")
            item.setToolTip(0, tooltip)
            if target >= today:
                item.setForeground(2, QColor("#66459a"))
            self.items.addTopLevelItem(item)
            if key == previous:
                self.items.setCurrentItem(item)
        self.empty.setVisible(not rows)
        self.empty.setText(tr("{date}에 등록된 일정이 없어요.").format(date=date_label(selected)) if self.scope.currentData() == "day" else
                           tr("달력에서 날짜를 고르고 새 일정을 추가해 보세요."))
        self.refresh_buttons()

    def refresh(self, key=None):
        today = self.today()
        weekday = self.calendar.locale().dayName(today.isoweekday(), QLocale.LongFormat)
        self.current_date.setText(i18n.calendar_date(today, weekday=False))
        self.current_meta.setText(self.calendar.locale().toString(QDate(today.year, 1, 1), {"ko":"yyyy년","en":"yyyy"}.get(i18n.language,"yyyy年")) + " · " + weekday)
        rows = ordered_reminders(read_reminders(self.records), today)
        upcoming = next((row for row in rows if row[2] >= today), None)
        self.next_badge.setVisible(upcoming is not None)
        self.next_badge.setText(countdown(upcoming[2], today) if upcoming else "")
        title = upcoming[1].title if upcoming else tr("다가오는 일정이 없어요")
        self.next_label.setText(title)
        self.next_label.setToolTip(title)
        self.next_date.setText(date_label(upcoming[2]) if upcoming else "")
        self.mark_calendar()
        self.refresh_rows(selected_key=key)

    def refresh_today(self):
        today = self.today()
        if today != self.shown_today:
            self.shown_today = today
            self.refresh()

    def selected_key(self):
        item = self.items.currentItem()
        return item.data(0, Qt.UserRole) if item else None

    def refresh_buttons(self):
        record = read_reminders(self.records).get(self.selected_key())
        enabled = record is not None
        self.edit.setEnabled(enabled)
        self.remove.setEnabled(enabled)
        self.detail.setVisible(enabled)
        if record:
            repeat = tr("매년 반복") if record.yearly else tr("한 번")
            when = record.at.strftime("%H:%M")
            if record.ahead is None:
                alert = tr("알림 꺼짐")
            elif record.ahead:
                alert = tr("{n}일 전과 당일").format(n=record.ahead) + " " + when
            else:
                alert = tr("당일") + " " + when
            self.detail.setText(f"{repeat} · {alert}")

    def add(self):
        self.edit_reminder()

    def change(self):
        key = self.selected_key()
        if key is not None:
            self.edit_reminder(key)

    def edit_reminder(self, key=None):
        old = read_reminders(self.records).get(key)
        editor = ReminderEditor(self, self.calendar.selectedDate().toPython(), old)
        if editor.exec() != QDialog.Accepted:
            return
        reminders = editor.reminders()
        if not reminders:
            return
        reminder = reminders[0]
        if old and (old.first_day, old.yearly, old.ahead) == (reminder.first_day, reminder.yearly, reminder.ahead):
            reminders[0] = replace(reminder, sent=old.sent)
        entries = {key or uuid4().hex: item.as_record() for item in reminders}
        self.records.update(entries)
        self.changed()
        if len(entries) > 1:
            self.scope.setCurrentIndex(0)
        elif self.scope.currentData() == "day":
            selected = self.calendar.selectedDate().toPython()
            if reminder.in_year(selected.year) != selected:
                self.calendar.setSelectedDate(QDate(reminder.next_day(self.today())))
        self.refresh(next(iter(entries)))

    def delete(self):
        key = self.selected_key()
        item = self.items.currentItem()
        if key is None or item is None:
            return
        prompt = QMessageBox(QMessageBox.Question, tr("일정 삭제"), tr("‘{name}’ 일정을 삭제할까요?").format(name=item.text(0)),
                             QMessageBox.Yes | QMessageBox.No, self)
        prompt.setTextFormat(Qt.PlainText)
        prompt.button(QMessageBox.Yes).setText(tr("삭제"))
        prompt.button(QMessageBox.No).setText(tr("취소"))
        prompt.setDefaultButton(QMessageBox.No)
        if prompt.exec() == QMessageBox.Yes:
            self.records.pop(key, None)
            self.changed()
            self.refresh()
