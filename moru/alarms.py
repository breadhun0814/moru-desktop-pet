from __future__ import annotations

import re
from . import i18n
from dataclasses import dataclass
from datetime import datetime, timedelta


@dataclass(frozen=True)
class AlarmRequest:
    when: datetime | None = None
    message: str = ""
    repeat: str = ""


_SPOKEN = r"[한두세네다섯여일이삼사오육칠팔구십곱덟아홉열스물무]+"
_NUMBER = rf"(?:\d+|{_SPOKEN})"
_DURATION = re.compile(rf"(?:{_NUMBER}\s*(?:시간|분|초)\s*)+(?:뒤|후)(?:에)?")
_PART = re.compile(rf"({_NUMBER})\s*(시간|분|초)")
_CLOCK = re.compile(
    rf"(?:(오전|오후|아침|저녁|밤)\s*)?({_NUMBER})\s*(?:시(?!간)(?:\s*(?:({_NUMBER})\s*분|(반)))?|:\s*(\d{{2}}))(?:에)?"
)
_REQUEST = re.compile(r"(?:알려\s*(?:줘|주세요|줄래|주라)|깨워\s*(?:줘|주세요|줄래)|(?:알람|알림|타이머)(?:을|를)?\s*(?:설정|맞춰|켜|해)?\s*(?:해|줘|주세요|줄래|두기|설정)*)\s*$")
_NUMBERS = dict(zip("일이삼사오육칠팔구", range(1, 10))) | {
    "한": 1, "두": 2, "세": 3, "네": 4, "다섯": 5, "여섯": 6,
    "일곱": 7, "여덟": 8, "아홉": 9, "열": 10, "스무": 20,
}


def _number(value):
    if value.isdecimal():
        return int(value) if len(value) <= 6 else -1
    if "십" in value:
        tens, _, ones = value.partition("십")
        return _NUMBERS.get(tens, 1 if not tens else -10) * 10 + _NUMBERS.get(ones, 0 if not ones else -100)
    for prefix, base in (("열", 10), ("스물", 20)):
        if value.startswith(prefix):
            return base + _NUMBERS.get(value[len(prefix):], 0 if value == prefix else -100)
    return _NUMBERS.get(value, -1)


def parse_alarm(text: str, now: datetime) -> AlarmRequest | None:
    text = re.sub(r"^모루(?:야)?[\s,，]+", "", text.strip(" .,!?。"))
    relative = re.fullmatch(
        r"(?:alarm in (\d{1,7}) minutes?|(\d{1,7})分後にアラーム|(\d{1,7})分钟后提醒我)", text, re.I)
    if relative:
        text = next(v for v in relative.groups() if v) + "분 뒤에 알람"
    request = _REQUEST.search(text)
    if not request:
        return None
    rest = text[:request.start()].strip()
    duration, clock = _DURATION.search(rest), _CLOCK.search(rest)
    if not (duration or clock or re.search(r"(?:알람|알림|타이머)", request.group())):
        return None
    repeat = "weekdays" if "평일" in rest else "daily" if "매일" in rest else ""
    if duration:
        parts = [(_number(value), unit) for value, unit in _PART.findall(duration.group())]
        seconds = sum(value * {"시간": 3600, "분": 60, "초": 1}[unit] for value, unit in parts)
        if repeat or any(value < 0 for value, _ in parts) or not 0 < seconds <= 366 * 86400:
            return AlarmRequest()
        when, match = now + timedelta(seconds=seconds), duration
    elif clock:
        meridiem, h, m, half, colon_minutes = clock.groups()
        hour, minute = _number(h), 30 if half else _number(m or colon_minutes or "0")
        if not (0 <= hour <= 23 and 0 <= minute <= 59) or (meridiem and not 1 <= hour <= 12):
            return AlarmRequest()
        if meridiem:
            hour = hour % 12 + (12 if meridiem in ("오후", "저녁", "밤") else 0)
        when = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
        if "모레" in rest:
            when += timedelta(days=2)
        elif "내일" in rest:
            when += timedelta(days=1)
        elif when <= now:
            if "오늘" in rest:
                return AlarmRequest()
            when += timedelta(days=1)
        while repeat == "weekdays" and when.weekday() >= 5:
            when += timedelta(days=1)
        match = clock
    else:
        return AlarmRequest()
    message = (rest[:match.start()] + " " + rest[match.end():]).strip(" ,，")
    message = re.sub(r"^(?:(?:오늘|내일|모레|평일|매일)(?:마다)?\s*)+", "", message)
    message = re.sub(r"(?:이?라고|하는\s*거|할\s*시간)$", "", message).strip()
    return AlarmRequest(when, message[:180] or "알람 시간이 됐다냥", repeat)


def alarm_timestamp(when: datetime) -> str:
    if i18n.language != "ko":
        return i18n.calendar_date(when, weekday=False) + " " + when.strftime("%H:%M:%S" if when.second else "%H:%M")
    period = "오전" if when.hour < 12 else "오후"
    seconds = f" {when.second}초" if when.second else ""
    return f"{when.month}월 {when.day}일 {period} {when.hour % 12 or 12}시 {when.minute:02d}분{seconds}"


def next_occurrence(when: datetime, repeat: str, now: datetime) -> datetime:
    next_time = max(when, now.replace(hour=when.hour, minute=when.minute, second=when.second,
                                     microsecond=when.microsecond))
    while next_time <= now or (repeat == "weekdays" and next_time.weekday() >= 5):
        next_time += timedelta(days=1)
    return next_time
