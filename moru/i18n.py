"""Local UI strings. Internal IDs, filenames and user content stay unchanged."""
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


def locale():
    return QLocale(CODES[language])


def tr(key):
    if key in _catalog:
        return _catalog[key][language]
    if " · " in key:
        return " · ".join(tr(part) for part in key.split(" · "))
    return key


def calendar_date(day, year=False, weekday=True):
    fmt = ("MMM d, yyyy" if year else "MMM d") if language == "en" else (
        ("yyyy년 " if year else "") + "M월 d일" if language == "ko" else
        ("yyyy年" if year else "") + "M月d日")
    return locale().toString(QDate(day.year, day.month, day.day), fmt + (" (ddd)" if weekday else ""))


def refresh(controller, old):
    """Relabel persistent controls without rebuilding chat history or reconnecting signals."""
    from PySide6.QtWidgets import QAbstractButton, QComboBox, QLabel, QMenu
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
    chat = controller.chat
    chat.welcome.itemAt(0).widget().setText(tr("모루"))
    chat.welcome.itemAt(1).widget().setText(tr("찾고 싶은 파일 이름을 입력해 달라냥"))
    chat.setWindowTitle(tr("모루 · 대화하기"))
    for w in chat.findChildren(QAbstractButton):
        w.setText(translated(w.text()))
        w.setToolTip(translated(w.toolTip()))
        w.setAccessibleName(translated(w.accessibleName()))
    for w in chat.findChildren(QLabel):
        if not chat.messages.isAncestorOf(w) and w is not chat.current:
            w.setText(translated(w.text()))
    for w in chat.findChildren(QComboBox):
        if w.objectName() in ("chatMode", "fileSearchOrder"):
            for i in range(w.count()):
                w.setItemText(i, translated(w.itemText(i)))
            w.setAccessibleName(translated(w.accessibleName()))
            w.setToolTip(translated(w.toolTip()))
    controller.tray.setToolTip(tr("모루 · 클릭하면 다시 표시"))
    controller.refresh_chatgpt_hint()
    if controller.current:
        controller.set_current(controller.current)
    if "index" not in controller.jobs.active:
        chat.status.setText(controller.search_status())
    if not controller.pet.action and not controller.pet.yard:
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
