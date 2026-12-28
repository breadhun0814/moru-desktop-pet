from __future__ import annotations

import ctypes as C
from ctypes import wintypes as W
from collections import Counter
from contextlib import ExitStack, contextmanager
from dataclasses import dataclass
from pathlib import Path
from random import choice
from uuid import UUID

from .library import check


class DesktopLayoutError(RuntimeError):
    pass


@dataclass(frozen=True)
class DesktopItem:
    pidl: int
    path: Path | None
    x: int
    y: int
    is_folder: bool = False


@dataclass(frozen=True)
class IconMove:
    path: Path
    before: tuple[int, int]
    after: tuple[int, int]


class Variant(C.Structure):
    _fields_ = [("kind", C.c_ushort), ("reserved", C.c_ushort * 3), ("value", C.c_int),
                ("padding", C.c_uint * 3)]


class MonitorInfo(C.Structure):
    _fields_ = [("size", W.DWORD), ("monitor", W.RECT), ("work", W.RECT), ("flags", W.DWORD),
                ("device", W.WCHAR * 32)]


Pointer = C.c_void_p
Int = C.c_int
Unsigned = C.c_uint
Point = W.POINT


def guid(value):
    return (C.c_ubyte * 16).from_buffer_copy(UUID(value).bytes_le)


def method(obj, slot, result, *signature):
    table = C.cast(obj, C.POINTER(C.POINTER(Pointer))).contents
    return C.WINFUNCTYPE(result, Pointer, *signature)(table[slot])


def com(obj, slot, signature, *args):
    return method(obj, slot, C.c_long, *signature)(obj, *args)


def require(result):
    if result < 0:
        raise DesktopLayoutError(f"Windows 바탕화면 아이콘을 읽거나 옮길 수 없어요. (0x{result & 0xffffffff:08X})")


def acquired(stack, obj):
    if not obj:
        raise DesktopLayoutError("Windows 바탕화면을 찾지 못했어요.")
    stack.callback(method(obj, 2, Unsigned), obj)
    return obj


@contextmanager
def desktop_view():
    ole = C.windll.ole32
    require(ole.CoInitializeEx(None, 2))
    with ExitStack() as stack:
        stack.callback(ole.CoUninitialize)
        windows = Pointer()
        require(ole.CoCreateInstance(
            guid("9ba05972-f6a8-11cf-a442-00a0c90a8f39"), None, 4,
            guid("85cb6900-4d95-11cf-960c-0080c7f4ee85"), C.byref(windows),
        ))
        acquired(stack, windows)
        dispatch, desktop, empty, handle = Pointer(), Variant(3), Variant(), Int()
        require(com(windows, 15, (Pointer, Pointer, Int, Pointer, Int, Pointer),
                    C.byref(desktop), C.byref(empty), 8, C.byref(handle), 1, C.byref(dispatch)))
        acquired(stack, dispatch)
        provider = Pointer()
        require(com(dispatch, 0, (Pointer, Pointer), guid("6d5140c1-7436-11ce-8034-00aa006009fa"), C.byref(provider)))
        acquired(stack, provider)
        browser = Pointer()
        require(com(provider, 3, (Pointer, Pointer, Pointer),
                    guid("4c96be40-915c-11cf-99d3-00aa004ae837"), guid("000214e2-0000-0000-c000-000000000046"),
                    C.byref(browser)))
        acquired(stack, browser)
        shell_view = Pointer()
        require(com(browser, 15, (Pointer,), C.byref(shell_view)))
        acquired(stack, shell_view)
        view = Pointer()
        require(com(shell_view, 0, (Pointer, Pointer), guid("cde725b0-ccc9-4519-917e-325d72fab4ce"), C.byref(view)))
        acquired(stack, view)
        folder = Pointer()
        require(com(view, 5, (Pointer, Pointer), guid("000214e6-0000-0000-c000-000000000046"), C.byref(folder)))
        acquired(stack, folder)
        hwnd = W.HWND()
        require(com(shell_view, 3, (Pointer,), C.byref(hwnd)))
        find_child = C.windll.user32.FindWindowExW
        find_child.argtypes = (W.HWND, W.HWND, W.LPCWSTR, W.LPCWSTR)
        find_child.restype = W.HWND
        icon_window = find_child(hwnd, None, "SysListView32", None) or hwnd
        origin = Point()
        origin_call = C.windll.user32.ClientToScreen
        origin_call.argtypes = (W.HWND, C.POINTER(Point))
        if not origin_call(icon_window, C.byref(origin)):
            raise DesktopLayoutError("바탕화면 아이콘의 좌표를 읽지 못했어요.")
        yield stack, view, folder, (origin.x, origin.y)


def filesystem_entry(folder, pidl):
    shell = C.windll.shell32
    item = Pointer()
    create = shell.SHCreateItemWithParent
    create.argtypes = (Pointer, Pointer, Pointer, Pointer, Pointer)
    if create(None, folder, pidl, guid("43826d1e-e718-42ee-bc55-a1e261c37bfe"), C.byref(item)) < 0 or not item:
        return None, False
    with ExitStack() as stack:
        acquired(stack, item)
        # Physical folders and files have SFGAO_FILESYSTEM. Shell-only icons such
        # as the Recycle Bin have no filesystem path on the desktop.
        filesystem, folder_flag = 0x40000000, 0x20000000
        attributes = Unsigned()
        if com(item, 6, (Unsigned, Pointer), filesystem | folder_flag, C.byref(attributes)) < 0:
            return None, False
        if not attributes.value & filesystem:
            return None, False
        path = Pointer()
        if com(item, 5, (Unsigned, Pointer), 0x80058000, C.byref(path)) >= 0 and path:
            stack.callback(C.windll.ole32.CoTaskMemFree, path)
            value = Path(C.wstring_at(path))
            if value.is_absolute():
                try:
                    # Some Shell items expose a folder view of a regular file.
                    is_folder = bool(attributes.value & folder_flag) and value.is_dir()
                except OSError:
                    is_folder = False
                return value, is_folder
    return None, False


def read_items(stack, view, folder, cancel):
    count = Int()
    require(com(view, 7, (Unsigned, Pointer), 2, C.byref(count)))
    items = []
    for index in range(count.value):
        check(cancel)
        pidl = Pointer()
        if com(view, 6, (Int, Pointer), index, C.byref(pidl)) < 0 or not pidl:
            continue
        stack.callback(C.windll.ole32.CoTaskMemFree, pidl)
        pos = Point()
        if com(view, 11, (Pointer, Pointer), pidl, C.byref(pos)) >= 0:
            path, is_folder = filesystem_entry(folder, pidl)
            items.append(DesktopItem(pidl.value, path, pos.x, pos.y, is_folder))
    return items


def monitor_info(handle):
    get_info = C.windll.user32.GetMonitorInfoW
    get_info.argtypes = (W.HMONITOR, C.POINTER(MonitorInfo))
    info = MonitorInfo()
    info.size = C.sizeof(info)
    return info if get_info(handle, C.byref(info)) else None


def desktop_monitor_device(hwnd):
    monitor_from_window = C.windll.user32.MonitorFromWindow
    monitor_from_window.argtypes = (W.HWND, W.DWORD)
    monitor_from_window.restype = W.HMONITOR
    handle = monitor_from_window(hwnd, 0)
    info = monitor_info(handle) if handle else None
    if info is None:
        raise DesktopLayoutError("모루가 있는 모니터를 확인하지 못했어요.")
    return info.device


def monitor_bounds(device, origin):
    matched = None
    callback = C.WINFUNCTYPE(W.BOOL, W.HMONITOR, W.HDC, Pointer, W.LPARAM)

    @callback
    def collect(handle, _dc, _rect, _param):
        nonlocal matched
        info = monitor_info(handle)
        if info is not None and info.device.casefold() == device.casefold():
            matched = info
            return False
        return True

    C.windll.user32.EnumDisplayMonitors(None, None, collect, 0)
    if matched is None:
        raise DesktopLayoutError("아이콘을 놓을 모니터를 찾지 못했어요.")
    x, y = origin
    rect = matched.work
    return (rect.left - x, rect.top - y, rect.right - x, rect.bottom - y), (matched.monitor.left, matched.monitor.top)


def icon_slots(items, bounds, spacing):
    left, top, right, bottom = bounds
    sx, sy = spacing
    inside = [item for item in items if left <= item.x < right and top <= item.y < bottom]
    if not inside:
        return [], []
    phase_x = Counter(item.x % sx for item in inside).most_common(1)[0][0]
    phase_y = Counter(item.y % sy for item in inside).most_common(1)[0][0]
    first_x = left + (phase_x - left) % sx
    first_y = top + (phase_y - top) % sy
    slots = [(x, y) for x in range(first_x, right - sx + 1, sx) for y in range(first_y, bottom - sy + 1, sy)]
    return inside, slots


def plan_icon_moves(items, bounds, spacing, organize):
    inside, slots = icon_slots(items, bounds, spacing)
    movable = [item for item in inside if item.path is not None]
    if not movable:
        return []

    def free_from(blockers):
        return [slot for slot in slots if not occupied(slot, spacing, blockers)]

    if not organize:
        vacancies = free_from(items)
        return [(choice(movable), choice(vacancies))] if vacancies else []
    movable.sort(key=lambda item: (not item.is_folder, item.path.name.casefold(), item.x, item.y))
    fixed = [item for item in items if item not in movable]
    available = free_from(fixed)
    count = min(len(movable), len(available))
    while count < len(movable):
        available = free_from([*fixed, *movable[count:]])
        if len(available) >= count:
            break
        count = len(available)
    return [(item, dest) for item, dest in zip(movable[:count], available) if (item.x, item.y) != dest]


def next_organize_move(items, bounds, spacing):
    planned = plan_icon_moves(items, bounds, spacing, True)
    if not planned:
        return None
    for item, destination in planned:
        if not occupied(destination, spacing, (other for other in items if other.pidl != item.pidl)):
            return item, destination
    # A cycle can be broken by parking one icon in a genuinely empty cell.
    _, slots = icon_slots(items, bounds, spacing)
    vacancy = next((slot for slot in reversed(slots) if not occupied(slot, spacing, items)), None)
    if vacancy is None:
        raise DesktopLayoutError("빈자리가 없어 남은 아이콘을 정리할 수 없어요.")
    return planned[0][0], vacancy


def occupied(destination, spacing, items):
    x, y = destination
    width, height = spacing
    return any(abs(x - icon.x) < width * .75 and abs(y - icon.y) < height * .75 for icon in items)


def set_positions(view, planned):
    pidls = (Pointer * len(planned))(*(item.pidl for item, _ in planned))
    points = (Point * len(planned))(*(Point(*dest) for _, dest in planned))
    require(com(view, 16, (Unsigned, Pointer, Pointer, Unsigned), len(planned), pidls, points, 0x80))


def icon_spacing(view):
    auto_arrange = com(view, 14, ())
    require(auto_arrange)
    if auto_arrange == 0:
        raise DesktopLayoutError("바탕화면 빈 곳을 우클릭 → 보기 → ‘아이콘 자동 정렬’을 끈 뒤 모루에서 모드를 다시 선택해 주세요. ‘아이콘을 그리드에 맞춤’은 그대로 두셔도 돼요.")
    spacing = Point()
    if com(view, 12, (Pointer,), C.byref(spacing)) < 0 or spacing.x <= 0 or spacing.y <= 0:
        # IFolderView.GetDefaultSpacing is available when GetSpacing has no current value.
        require(com(view, 13, (Pointer,), C.byref(spacing)))
    if spacing.x <= 0 or spacing.y <= 0:
        raise DesktopLayoutError("Windows 바탕화면의 아이콘 간격을 읽지 못했어요.")
    return spacing.x, spacing.y


def plan_desktop_move(device, organize, cancel):
    with desktop_view() as (stack, view, folder, origin):
        spacing = icon_spacing(view)
        bounds, monitor_origin = monitor_bounds(device, origin)
        items = read_items(stack, view, folder, cancel)
        if organize:
            planned = next_organize_move(items, bounds, spacing)
        else:
            planned = next(iter(plan_icon_moves(items, bounds, spacing, False)), None)
        check(cancel)
        left, top, right, bottom = bounds
        has_movable_icons = any(item.path is not None and left <= item.x < right and top <= item.y < bottom
                                for item in items)
        if not planned:
            return None, monitor_origin, has_movable_icons
        item, (x, y) = planned
        ox, oy = origin
        return IconMove(item.path, (item.x + ox, item.y + oy), (x + ox, y + oy)), monitor_origin, has_movable_icons


def place_desktop_icon(device, move, cancel):
    with desktop_view() as (stack, view, folder, origin):
        spacing = icon_spacing(view)
        bounds, _ = monitor_bounds(device, origin)
        items = read_items(stack, view, folder, cancel)
        ox, oy = origin
        source = next((item for item in items if item.path == move.path and
                       (item.x + ox, item.y + oy) == move.before), None)
        dest = (move.after[0] - ox, move.after[1] - oy)
        left, top, right, bottom = bounds
        sx, sy = spacing
        if (source is None or not (left <= source.x < right and top <= source.y < bottom)
                or not (left <= dest[0] <= right - sx and top <= dest[1] <= bottom - sy)
                or occupied(dest, spacing, (item for item in items if item.pidl != source.pidl))):
            return False
        check(cancel)
        set_positions(view, [(source, dest)])
        position = Point()
        return (com(view, 11, (Pointer, Pointer), source.pidl, C.byref(position)) >= 0
                and (position.x, position.y) != (source.x, source.y))
