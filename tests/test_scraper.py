import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

import requests

import cga_scraper as scraper


class PublicationTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.output = Path(directory.name) / "cga.ics"
        self.output.write_text("previous calendar", encoding="utf-8")
        self.enterContext(patch.object(scraper, "OUTPUT_ICS", self.output))
        self.fetch_events_for_day = self.enterContext(
            patch.object(scraper, "fetch_events_for_day")
        )
        self.parse_events_from_html = self.enterContext(
            patch.object(scraper, "parse_events_from_html")
        )
        self.enterContext(patch.object(scraper.time, "sleep"))
        self.event = scraper.Event(datetime(2026, 12, 14, 10), "Committee meeting")

    def test_success_publishes_unique_events(self):
        self.parse_events_from_html.return_value = [self.event]
        scraper.main()
        calendar = self.output.read_text(encoding="utf-8")
        self.assertEqual(calendar.count("BEGIN:VEVENT"), 1)
        self.assertIn("DTSTART;TZID=America/New_York:20261214T100000", calendar)
        self.assertEqual(self.fetch_events_for_day.call_count, 14)

    def test_failed_day_preserves_previous_calendar(self):
        self.fetch_events_for_day.side_effect = [requests.Timeout("unavailable")] + ["html"] * 13
        self.parse_events_from_html.return_value = [self.event]
        with self.assertRaisesRegex(RuntimeError, "Failed to scrape 1 day"):
            scraper.main()
        self.assertEqual(self.output.read_text(encoding="utf-8"), "previous calendar")

    def test_empty_run_preserves_previous_calendar(self):
        self.parse_events_from_html.return_value = []
        with self.assertRaisesRegex(RuntimeError, "No events found"):
            scraper.main()
        self.assertEqual(self.output.read_text(encoding="utf-8"), "previous calendar")

    def test_start_date_uses_new_york_at_utc_midnight(self):
        class FrozenDatetime(datetime):
            @classmethod
            def now(cls, tz=None):
                instant = datetime(2026, 12, 14, 1, tzinfo=timezone.utc)
                return instant.astimezone(tz) if tz else instant.replace(tzinfo=None)

        self.parse_events_from_html.return_value = [self.event]
        with patch.object(scraper, "datetime", FrozenDatetime):
            scraper.main()
        self.assertEqual(self.fetch_events_for_day.call_args_list[0].args[0].isoformat(), "2026-12-13")


class HttpTests(unittest.TestCase):
    def test_http_error_is_not_parsed_as_calendar_html(self):
        with patch.object(scraper, "session") as session:
            session.asp_tokens = {}
            session.post.return_value.raise_for_status.side_effect = requests.HTTPError("503")
            with self.assertRaises(requests.HTTPError):
                scraper.fetch_events_for_day(datetime(2026, 12, 14).date())


if __name__ == "__main__":
    unittest.main()
