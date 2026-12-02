"""Functional and privacy tests for Calendar responses.

All Calendar tool responses are simulated.
No external API requests or event modifications are required.
"""

import json
import sys
import unittest

from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from cognivex.calendar import calendar_responses as responses


START = "2026-12-02T10:00:00+05:30"
END = "2026-12-02T11:00:00+05:30"

PRIVATE_ID = "synthetic-private-event-id"
PRIVATE_LINK = "https://example.invalid/private-event"

EVENT = {
    "id": PRIVATE_ID,
    "summary": "Synthetic Test Event",
    "start": START,
    "end": END,
    "htmlLink": PRIVATE_LINK,
    "description": "Synthetic private description",
    "status": "confirmed",
}


class CalendarResponseTests(unittest.TestCase):

    def schedule(self, payload):
        """Return a formatted schedule from simulated tool data."""

        with patch.object(
            responses,
            "get_today_schedule",
        ) as mocked:

            mocked.invoke.return_value = json.dumps(payload)

            answer = responses.get_schedule_response()

            mocked.invoke.assert_called_once_with({})

        return answer

    def availability(self, payload):
        """Return availability from simulated tool data."""

        with patch.object(
            responses,
            "check_calendar_availability",
        ) as mocked:

            mocked.invoke.return_value = json.dumps(payload)

            answer = responses.get_availability_response(
                START,
                END,
            )

            mocked.invoke.assert_called_once_with(
                {
                    "start_time": START,
                    "end_time": END,
                }
            )

        return answer

    def test_01_valid_json(self):

        result = responses.parse_tool_response(
            '{"success": true}'
        )

        self.assertTrue(result["success"])

    def test_02_invalid_json(self):

        with self.assertRaises(ValueError):
            responses.parse_tool_response("invalid json")

    def test_03_invalid_structure(self):

        with self.assertRaises(ValueError):
            responses.parse_tool_response("[]")

    def test_04_api_failure_detection(self):

        with self.assertRaises(RuntimeError):
            responses.parse_tool_response(
                '{"success": false}'
            )

    def test_05_event_formatting(self):

        answer = responses.format_event(EVENT)

        self.assertIn(EVENT["summary"], answer)
        self.assertIn(START, answer)
        self.assertIn(END, answer)

    def test_06_private_identifier_protection(self):

        answer = responses.format_event(EVENT)

        self.assertNotIn(PRIVATE_ID, answer)
        self.assertNotIn(PRIVATE_LINK, answer)
        self.assertNotIn(EVENT["description"], answer)

    def test_07_empty_schedule(self):

        answer = self.schedule(
            {
                "event_count": 0,
                "events": [],
                "timezone": "Asia/Colombo",
            }
        )

        self.assertIn(
            "No events scheduled for today.",
            answer,
        )

    def test_08_populated_schedule(self):

        answer = self.schedule(
            {
                "event_count": 1,
                "events": [EVENT],
                "timezone": "Asia/Colombo",
            }
        )

        self.assertIn("Today's events: 1", answer)
        self.assertIn(EVENT["summary"], answer)
        self.assertIn(START, answer)
        self.assertIn(END, answer)
        self.assertNotIn(PRIVATE_ID, answer)
        self.assertNotIn(PRIVATE_LINK, answer)

    def test_09_incorrect_event_count(self):

        answer = self.schedule(
            {
                "event_count": 2,
                "events": [EVENT],
                "timezone": "Asia/Colombo",
            }
        )

        self.assertIn(
            "Unable to retrieve today's schedule.",
            answer,
        )

    def test_10_incorrect_timezone(self):

        answer = self.schedule(
            {
                "event_count": 0,
                "events": [],
                "timezone": "UTC",
            }
        )

        self.assertIn(
            "Unable to retrieve today's schedule.",
            answer,
        )

    def test_11_schedule_api_failure(self):

        answer = self.schedule(
            {
                "success": False,
                "error": "TimeoutError",
                "message": PRIVATE_ID,
            }
        )

        self.assertIn(
            "Unable to retrieve today's schedule.",
            answer,
        )

        self.assertNotIn(PRIVATE_ID, answer)

    def test_12_free_interval(self):

        answer = self.availability(
            {
                "success": True,
                "available": True,
                "start": START,
                "end": END,
                "conflicts": [],
            }
        )

        self.assertIn("Availability: FREE", answer)
        self.assertIn("No conflicting events.", answer)
        self.assertIn(START, answer)
        self.assertIn(END, answer)

    def test_13_busy_interval(self):

        answer = self.availability(
            {
                "success": True,
                "available": False,
                "start": START,
                "end": END,
                "conflicts": [EVENT],
            }
        )

        self.assertIn("Availability: BUSY", answer)
        self.assertIn("Conflicting events: 1", answer)
        self.assertIn(EVENT["summary"], answer)
        self.assertNotIn(PRIVATE_ID, answer)
        self.assertNotIn(PRIVATE_LINK, answer)

    def test_14_inconsistent_availability(self):

        answer = self.availability(
            {
                "success": True,
                "available": True,
                "start": START,
                "end": END,
                "conflicts": [EVENT],
            }
        )

        self.assertIn(
            "Unable to check Calendar availability.",
            answer,
        )

        self.assertNotIn("Availability: FREE", answer)

    def test_15_availability_api_failure(self):

        answer = self.availability(
            {
                "success": False,
                "error": "TimeoutError",
                "message": PRIVATE_ID,
            }
        )

        self.assertIn(
            "Unable to check Calendar availability.",
            answer,
        )

        self.assertNotIn(PRIVATE_ID, answer)

    def test_16_invalid_availability_type(self):

        answer = self.availability(
            {
                "success": True,
                "available": "true",
                "start": START,
                "end": END,
                "conflicts": [],
            }
        )

        self.assertIn(
            "Unable to check Calendar availability.",
            answer,
        )


if __name__ == "__main__":

    print("=== CALENDAR RESPONSE VERIFICATION ===")
    print("Test mode: Mocked Calendar tool responses")
    print("Google API requests: 0")
    print("LLM requests: 0")
    print("Calendar event modifications: 0")
    print()

    suite = unittest.defaultTestLoader.loadTestsFromTestCase(
        CalendarResponseTests
    )

    runner = unittest.TextTestRunner(
        stream=sys.stdout,
        verbosity=2,
    )

    result = runner.run(suite)

    passed = (
        result.testsRun
        - len(result.failures)
        - len(result.errors)
        - len(result.skipped)
    )

    print("\n=== RESPONSE TEST SUMMARY ===")
    print("Total tests:", result.testsRun)
    print("Passed:", passed)
    print("Failures:", len(result.failures))
    print("Errors:", len(result.errors))
    print("Skipped:", len(result.skipped))

    print(
        "Calendar response verification:",
        "PASS" if result.wasSuccessful() else "FAIL",
    )

    raise SystemExit(
        0 if result.wasSuccessful() else 1
    )
