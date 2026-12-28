"""Local UI strings. Internal IDs, filenames and user content stay unchanged."""
import re
from pathlib import Path
from PySide6.QtCore import QLocale, QDate

LANGUAGES = {"ko": "한국어", "en": "English", "ja": "日本語", "zh": "简体中文"}
CODES = dict(zip(LANGUAGES, ("ko_KR", "en_US", "ja_JP", "zh_CN")))
_catalog = {}
for row in (Path(__file__).parent / "assets/languages.tsv").read_text("utf-8-sig").splitlines():
    if row:
        cells = row.split("|")
        if len(cells) != 4 or not all(cells) or cells[0] in _catalog:
            raise ValueError(f"Invalid translation: {row}")
        _catalog[cells[0]] = dict(zip(LANGUAGES, cells))
language = "ko"


def use(code):
    global language
    language = code if code in LANGUAGES else "ko"
    QLocale.setDefault(locale())


def ui_family(available):
    if language == "ja":
        for family in ("Meiryo", "メイリオ", "Noto Sans JP", "Yu Gothic UI", "Yu Gothic", "MS Gothic"):
            if family in available:
                return family
    return "Malgun Gothic"


def locale():
    return QLocale(CODES[language])


def tr(key):
    if key in _catalog:
        return _catalog[key][language]
    if " · " in key:
        return " · ".join(tr(part) for part in key.split(" · "))
    if key.endswith(")") and " (" in key:
        prefix, details = key.split(" (", 1)
        if prefix in _catalog:
            return tr(prefix) + " (" + details
    return key


def alarm_text(message):
    return tr(message) if message == "알람 시간이 됐다냥" else message


def position(value):
    value = re.sub(r"^(\d+)쪽", lambda m: tr("{n}쪽").format(n=m[1]), value)
    return re.sub(r"문단 (\d+)$", lambda m: tr("문단 {n}").format(n=m[1]), value)


def calendar_date(day, year=False, weekday=True):
    fmt = ("MMM d, yyyy" if year else "MMM d") if language == "en" else (
        ("yyyy년 " if year else "") + "M월 d일" if language == "ko" else
        ("yyyy年" if year else "") + "M月d日")
    return locale().toString(QDate(day.year, day.month, day.day), fmt + (" (ddd)" if weekday else ""))


def refresh(controller, old):
    """Relabel persistent controls without rebuilding chat history or reconnecting signals."""
    from PySide6.QtWidgets import QAbstractButton, QComboBox, QLabel, QWidget
    lookup = {values[old]: key for key, values in _catalog.items()}

    def translated(value):
        return tr(lookup.get(value, value))

    def menu_labels(menu):
        for action in menu.actions():
            child = action.menu()
            if child:
                child.setTitle(translated(child.title()))
                menu_labels(child)
            else:
                action.setText(translated(action.text()))

    for menu in (controller.menu, controller.tray_menu):
        menu_labels(menu)
    controller.update_yard_menu()
    for prop in (controller.tower, controller.wheel, controller.hammock,
                 controller.toy, controller.tunnel, controller.ball):
        prop.setWindowTitle(tr(prop.TITLE))
        prop.setToolTip(translated(prop.toolTip()))
    controller.tower.bell.setToolTip(tr("낮잠 종 · 모루 깨우기"))
    for notice in (controller.notification_notice, controller.download_notice):
        if notice is None:
            continue
        notice.setWindowTitle(translated(notice.windowTitle()))
        for button in notice.findChildren(QAbstractButton):
            button.setText(translated(button.text()))
            button.setAccessibleName(translated(button.accessibleName()))
        if notice is controller.download_notice or not notice.property("notificationApp"):
            title = notice.findChild(QLabel, "notificationTitle")
            if title:
                title.setText(translated(title.text()))
            body = notice.findChild(QLabel, "notificationMessage")
            if body and body.text() == _catalog["알람 시간이 됐다냥"][old]:
                body.setText(tr("알람 시간이 됐다냥"))
    chat = controller.chat
    for widget in chat.findChildren(QWidget):
        if widget.window() == chat and not chat.messages.isAncestorOf(widget):
            widget.setAccessibleName(translated(widget.accessibleName()))
            widget.setToolTip(translated(widget.toolTip()))
    if controller.file_results is not None and not controller.file_results.loading:
        controller.file_results.render_page()
    chat.welcome.itemAt(0).widget().setText(tr("모루"))
    chat.welcome.itemAt(1).widget().setText(tr("찾고 싶은 파일 이름을 입력해 달라냥"))
    chat.setWindowTitle(tr("모루 · 대화하기"))
    for w in chat.findChildren(QAbstractButton):
        w.setText(translated(w.text()))
        w.setToolTip(translated(w.toolTip()))
        w.setAccessibleName(translated(w.accessibleName()))
    for w in chat.findChildren(QLabel):
        if w.property("cardHeading") or (not chat.messages.isAncestorOf(w) and w is not chat.current):
            w.setText(translated(w.text()))
    for w in chat.findChildren(QComboBox):
        if w.objectName() in ("chatMode", "fileSearchOrder"):
            for i in range(w.count()):
                w.setItemText(i, translated(w.itemText(i)))
            w.setAccessibleName(translated(w.accessibleName()))
            w.setToolTip(translated(w.toolTip()))
    controller.tray.setToolTip(tr("모루 · 클릭하면 다시 표시"))
    controller.refresh_chatgpt_hint()
    controller.set_current(controller.current)
    controller.pet.setWindowTitle(tr("모루"))
    music = controller.music
    if music.popup:
        music.popup.setWindowTitle(tr("모루 · 음악 감상"))
        for button in music.controls.values():
            button.setText(translated(button.text()))
    if "index" in controller.jobs.active:
        chat.status.setText(translated(chat.status.text()))
    else:
        chat.status.setText(controller.search_status())
    if controller.pet.action or controller.pet.yard:
        controller.pet.setToolTip(translated(controller.pet.toolTip()))
    else:
        from .maltese import NAMES
        controller.pet.setToolTip(tr(NAMES.get(controller.pet.character, "모루")) + " · " + tr("우클릭 메뉴"))


def local_command(text, actions):
    if language == "ko":
        return None
    term = text.casefold()
    if term in ("hello", "hi", "こんにちは", "你好"):
        return ("greet", "", ())
    if term.startswith("find "):
        return ("find", text[5:].strip(), ())
    for prefix in ("検索 ", "搜索 "):
        if term.startswith(prefix):
            return ("find", text[len(prefix):].strip(), ())
    for i, name in enumerate(actions, 1):
        if term == tr(name).casefold():
            return ("action", text, (i,))
    return None
