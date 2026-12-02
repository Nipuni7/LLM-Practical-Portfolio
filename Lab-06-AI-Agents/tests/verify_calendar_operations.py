"""Test calendar operations without contacting Google services."""

import sys
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from cognivex.calendar import calendar_operations as operations


TEST_CALENDAR_ID = "synthetic-test@group.calendar.google.com"

START = "2030-01-15T10:00:00+05:30"
END = "2030-01-15T11:00:00+05:30"

SAMPLE_EVENT = {
    "id": "synthetic-event-001",
    "summary": "Synthetic study session",
    "start": {"dateTime": START},
    "end": {"dateTime": END},
    "status": "confirmed",
    "transparency": "opaque",
}


class CalendarOperationsTests(unittest.TestCase):

    def setUp(self):
        self.service = Mock()
        self.events = self.service.events.return_value

        self.events.list.return_value.execute.return_value = {
            "items": []
        }

        self.events.insert.return_value.execute.return_value = {
            **SAMPLE_EVENT,
            "htmlLink": "https://example.invalid/test-event",
        }

        config_patch = patch.object(
            operations,
            "get_calendar_id",
            return_value=TEST_CALENDAR_ID,
        )

        service_patch = patch.object(
            operations,
            "get_calendar_service",
            return_value=self.service,
        )

        self.get_id = config_patch.start()
        self.get_service = service_patch.start()

        self.addCleanup(config_patch.stop)
        self.addCleanup(service_patch.stop)

    def test_01_schedule_uses_configured_calendar(self):
        operations.get_events_between(START, END)

        arguments = self.events.list.call_args.kwargs

        self.assertEqual(
            arguments["calendarId"],
            TEST_CALENDAR_ID,
        )

        self.assertNotEqual(
            arguments["calendarId"],
            "primary",
        )

    def test_02_event_creation_uses_configured_calendar(self):
        result = operations.create_calendar_event(
            title="Synthetic study session",
            start_time=START,
            end_time=END,
            confirmed=True,
        )

        self.assertTrue(result["created"])

        arguments = self.events.insert.call_args.kwargs

        self.assertEqual(
            arguments["calendarId"],
            TEST_CALENDAR_ID,
        )

        self.assertEqual(
            arguments["body"]["start"]["timeZone"],
            "Asia/Colombo",
        )

        self.assertEqual(
            arguments["body"]["end"]["timeZone"],
            "Asia/Colombo",
        )

    def test_03_missing_configuration_blocks_retrieval(self):
        self.get_id.side_effect = FileNotFoundError(
            "Synthetic missing configuration"
        )

        with self.assertRaises(FileNotFoundError):
            operations.get_events_between(START, END)

        self.get_service.assert_not_called()
        self.events.list.assert_not_called()

    def test_04_missing_configuration_blocks_creation(self):
        self.get_id.side_effect = FileNotFoundError(
            "Synthetic missing configuration"
        )

        with self.assertRaises(FileNotFoundError):
            operations.create_calendar_event(
                "Synthetic event",
                START,
                END,
                confirmed=True,
            )

        self.get_service.assert_not_called()
        self.events.insert.assert_not_called()

    def test_05_unconfirmed_creation_is_blocked(self):
        result = operations.create_calendar_event(
            "Synthetic event",
            START,
            END,
            confirmed=False,
        )

        self.assertFalse(result["created"])
        self.get_service.assert_not_called()
        self.events.insert.assert_not_called()

    def test_06_overlapping_event_is_blocked(self):
        self.events.list.return_value.execute.return_value = {
            "items": [SAMPLE_EVENT]
        }

        result = operations.create_calendar_event(
            "Conflicting synthetic event",
            START,
            END,
            confirmed=True,
        )

        self.assertFalse(result["created"])
        self.assertEqual(len(result["conflicts"]), 1)
        self.events.insert.assert_not_called()

    def test_07_available_time_interval(self):
        result = operations.check_availability(
            START,
            END,
        )

        self.assertTrue(result["available"])
        self.assertEqual(result["conflicts"], [])

    def test_08_cancelled_event_does_not_block(self):
        self.events.list.return_value.execute.return_value = {
            "items": [
                {**SAMPLE_EVENT, "status": "cancelled"}
            ]
        }

        result = operations.check_availability(
            START,
            END,
        )

        self.assertTrue(result["available"])

    def test_09_transparent_event_does_not_block(self):
        self.events.list.return_value.execute.return_value = {
            "items": [
                {**SAMPLE_EVENT, "transparency": "transparent"}
            ]
        }

        result = operations.check_availability(
            START,
            END,
        )

        self.assertTrue(result["available"])

    def test_10_invalid_time_range_is_rejected(self):
        with self.assertRaises(ValueError):
            operations.get_events_between(END, START)

        self.get_service.assert_not_called()

    def test_11_empty_event_title_is_rejected(self):
        with self.assertRaises(ValueError):
            operations.create_calendar_event(
                "   ",
                START,
                END,
                confirmed=True,
            )

        self.get_service.assert_not_called()

    def test_12_timezone_normalization(self):
        parsed = operations.parse_datetime(
            "2030-01-15T04:30:00Z"
        )

        self.assertEqual(parsed.isoformat(), START)

    def test_13_pagination_retrieves_all_events(self):
        second_event = {
            **SAMPLE_EVENT,
            "id": "synthetic-event-002",
        }

        self.events.list.return_value.execute.side_effect = [
            {
                "items": [SAMPLE_EVENT],
                "nextPageToken": "synthetic-page-2",
            },
            {
                "items": [second_event],
            },
        ]

        result = operations.get_events_between(
            START,
            END,
        )

        self.assertEqual(len(result), 2)
        self.assertEqual(self.events.list.call_count, 2)

        calls = self.events.list.call_args_list

        for call in calls:
            self.assertEqual(
                call.kwargs["calendarId"],
                TEST_CALENDAR_ID,
            )

        self.assertEqual(
            calls[1].kwargs["pageToken"],
            "synthetic-page-2",
        )

    def test_14_todays_schedule_uses_local_day(self):
        operations.get_todays_events()

        arguments = self.events.list.call_args.kwargs

        start = operations.parse_datetime(
            arguments["timeMin"]
        )

        end = operations.parse_datetime(
            arguments["timeMax"]
        )

        self.assertEqual(start.hour, 0)
        self.assertEqual(start.minute, 0)
        self.assertEqual(start.second, 0)
        self.assertEqual(start.microsecond, 0)
        self.assertEqual((end - start).total_seconds(), 86400)

        self.assertEqual(
            arguments["calendarId"],
            TEST_CALENDAR_ID,
        )


if __name__ == "__main__":
    print("=== CALENDAR OPERATIONS MOCK TESTS ===")
    print("Test data: Synthetic")
    print("Google service: Mocked")
    print("Live Google API requests: None")
    print()

    suite = unittest.defaultTestLoader.loadTestsFromTestCase(
        CalendarOperationsTests
    )

    runner = unittest.TextTestRunner(
        stream=sys.stdout,
        verbosity=2,
    )

    result = runner.run(suite)

    failed = len(result.failures) + len(result.errors)

    print("\n=== TEST SUMMARY ===")
    print("Total tests:", result.testsRun)
    print("Passed:", result.testsRun - failed)
    print("Failed:", failed)
    print("Actual calendar events created: 0")
    print("Private Calendar ID displayed: NO")
    print("Live Google API requests executed: NO")

    print(
        "Calendar operations verification:",
        "PASS" if result.wasSuccessful() else "FAIL",
    )

    raise SystemExit(
        0 if result.wasSuccessful() else 1
    )
