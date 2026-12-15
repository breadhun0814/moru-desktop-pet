import unittest
from datetime import date, datetime, time

from moru.reminders import Reminder, countdown, matching_reminders, read_reminders, reminder_query


class ReminderTests(unittest.TestCase):
    def test_calendar_day_count_across_year(self):
        today = date(2026, 12, 30)
        self.assertEqual(countdown(date(2027, 1, 2), today), "D-3")
        self.assertEqual(countdown(today, today), "D-Day")
        self.assertEqual(countdown(date(2026, 12, 27), today), "D+3")

    def test_yearly_rule_and_leap_day(self):
        wedding = Reminder("결혼기념일", date(2024, 2, 29), yearly=True)
        self.assertIsNone(wedding.in_year(2023))
        self.assertEqual(wedding.next_day(date(2027, 2, 1)), date(2027, 2, 28))
        self.assertEqual(wedding.next_day(date(2027, 3, 1)), date(2028, 2, 29))

    def test_alert_on_lead_and_day_but_only_after_time(self):
        wedding = Reminder("결혼기념일", date(2025, 1, 2), True, 7, time(9, 30), (date(2026, 12, 26),))
        self.assertIsNone(wedding.due(datetime(2026, 12, 26, 11)))
        self.assertIsNone(wedding.due(datetime(2027, 1, 2, 9, 29)))
        self.assertEqual(wedding.due(datetime(2027, 1, 2, 9, 30)), date(2027, 1, 2))
        self.assertEqual(Reminder("새 일정", date(2027, 1, 2), ahead=7)
                         .due(datetime(2026, 12, 26, 12)), date(2027, 1, 2))
        self.assertIsNone(Reminder("알림 끈 일정", date(2027, 1, 2), ahead=None)
                          .due(datetime(2027, 1, 2, 18)))

    def test_local_lookup_and_record_round_trip(self):
        query = reminder_query("모루야, 결혼 기념일까지 며칠 남았어?")
        self.assertEqual(query, "결혼 기념일")
        self.assertEqual(reminder_query("다음 일정 알려줘"), "")
        self.assertEqual(reminder_query("오늘 일정 뭐야?"), "오늘")
        self.assertIsNone(reminder_query("일정표 파일 찾아줘"))
        self.assertIsNone(reminder_query("10분 뒤에 알려줘"))
        reminder = Reminder("결혼기념일", date(2025, 1, 2), True, 7, time(9, 30))
        records = read_reminders({"valid": reminder.as_record(), "broken": {"day": "bad"}})
        self.assertEqual(records, {"valid": reminder})
        self.assertEqual(matching_reminders(records, query, date(2026, 12, 15))[0][2], date(2027, 1, 2))
