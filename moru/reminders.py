from __future__ import annotations

import re
from calendar import monthrange
from dataclasses import dataclass
from datetime import date, datetime, time


@dataclass(frozen=True)
class Reminder:
    title: str
    first_day: date
    yearly: bool = False
    ahead: int | None = 0
    at: time = time(9)
    sent: tuple[date, ...] = ()

    def in_year(self, year: int) -> date | None:
        if not self.yearly:
            return self.first_day if self.first_day.year == year else None
        if year < self.first_day.year:
            return None
        month = self.first_day.month
        return date(year, month, min(self.first_day.day, monthrange(year, month)[1]))

    def next_day(self, today: date) -> date:
        if not self.yearly or self.first_day >= today:
            return self.first_day
        occurrence = self.in_year(today.year)
        if occurrence < today and today.year < date.max.year:
            return self.in_year(today.year + 1)
        return occurrence

    def due(self, now: datetime) -> date | None:
        today = now.date()
        if self.ahead is None or today in self.sent or now.time() < self.at:
            return None
        target = self.next_day(today)
        return target if (target - today).days in (0, self.ahead) else None

    def as_record(self) -> dict:
        return dict(title=self.title, day=self.first_day.isoformat(), yearly=self.yearly, ahead=self.ahead,
                    at=self.at.isoformat(timespec="minutes"), sent=[day.isoformat() for day in self.sent])


def read_reminders(records: dict) -> dict[str, Reminder]:
    reminders = {}
    for key, raw in records.items():
        try:
            title = raw["title"].strip()
            first_day = date.fromisoformat(raw["day"])
            yearly = raw["yearly"]
            ahead = raw["ahead"]
            at = time.fromisoformat(raw["at"])
            if not title or type(yearly) is not bool or at.tzinfo is not None:
                continue
            if ahead is not None and (type(ahead) is not int or not 0 <= ahead <= 365):
                continue
            sent = tuple(date.fromisoformat(day) for day in raw.get("sent", ()))
            reminders[key] = Reminder(title[:80], first_day, yearly, ahead, at, sent)
        except (AttributeError, KeyError, TypeError, ValueError):
            continue
    return reminders


def countdown(day: date, today: date) -> str:
    delta = (day - today).days
    if delta == 0:
        return "D-Day"
    return f"D{-delta:+d}"


def date_label(day: date) -> str:
    return f"{day.month}월 {day.day}일 ({'월화수목금토일'[day.weekday()]})"


def ordered_reminders(reminders: dict[str, Reminder], today: date):
    rows = [(key, reminder, reminder.next_day(today)) for key, reminder in reminders.items()]
    return sorted(rows, key=lambda row: (row[2] < today, abs((row[2] - today).days), row[1].title.casefold()))


def reminder_query(text: str) -> str | None:
    text = re.sub(r"^모루(?:야)?[\s,，]+", "", text.strip(" .,!?。？！"))
    if re.fullmatch(r"(?:다음|다가오는|오늘의?)\s*일정(?:을|이)?\s*(?:알려\s*(?:줘|주세요|줄래)|뭐야|보여\s*줘)?", text):
        return "" if not text.startswith("오늘") else "오늘"
    match = re.fullmatch(r"(.+?)(?:까지\s*며칠\s*남았(?:어|나요|지|니)?|\s*디\s*데이|\s*d\s*-?\s*(?:day|데이))"
                         r"\s*(?:알려\s*(?:줘|주세요|줄래)|가?\s*뭐야)?", text, re.IGNORECASE)
    return match.group(1).strip() if match else None


def matching_reminders(reminders: dict[str, Reminder], query: str, today: date):
    rows = ordered_reminders(reminders, today)
    if not query:
        return [row for row in rows if row[2] >= today]
    if query == "오늘":
        return [row for row in rows if row[2] == today]
    normalized = re.sub(r"\s+", "", query).casefold()
    names = [(re.sub(r"\s+", "", row[1].title).casefold(), row) for row in rows]
    exact = [row for name, row in names if name == normalized]
    return exact or [row for name, row in names if normalized in name]
