import unittest
from datetime import datetime, timedelta

from moru.alarms import next_occurrence, parse_alarm


class AlarmTests(unittest.TestCase):
    now = datetime(2026, 12, 18, 17, 30)

    def test_spoken_delay_and_message(self):
        request = parse_alarm("모루야, 한 시간 오분 뒤에 빨래 꺼내라고 알려줘", self.now)
        self.assertEqual(request.when, self.now + timedelta(hours=1, minutes=5))
        self.assertEqual(request.message, "빨래 꺼내")

    def test_natural_clock_with_half_hour(self):
        request = parse_alarm("내일 오전 여덟 시 반에 약 먹으라고 알려줘", self.now)
        self.assertEqual(request.when, datetime(2026, 12, 19, 8, 30))

    def test_weekdays_skip_weekends_and_missed_repeats(self):
        request = parse_alarm("평일 오후 4시 알람 맞춰줘", self.now)
        self.assertEqual(request.when, datetime(2026, 12, 21, 16))
        self.assertEqual(request.repeat, "weekdays")
        self.assertEqual(next_occurrence(request.when, request.repeat, datetime(2026, 12, 26, 18)),
                         datetime(2026, 12, 28, 16))

    def test_other_requests_and_invalid_alarms(self):
        self.assertIsNone(parse_alarm("파일 경로 알려줘", self.now))
        self.assertIsNone(parse_alarm("모루야 점프해줘", self.now))
        self.assertIsNone(parse_alarm("오늘 오전 8시 알람", self.now).when)
        self.assertIsNone(parse_alarm("오후 25시 알람", self.now).when)
        self.assertIsNone(parse_alarm("0초 뒤 알려줘", self.now).when)
