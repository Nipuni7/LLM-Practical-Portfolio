"""Verify populated schedule retrieval using a simulated date."""

import json
import sys
from datetime import datetime
from pathlib import Path
from unittest.mock import patch
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from cognivex.calendar import calendar_operations

from cognivex.calendar.calendar_config import (
    load_calendar_config,
)

from cognivex.tools.calendar_tools import (
    get_today_schedule,
)


TITLE = "Cognivex AI - Lab 06 Test Event"
START = "2026-12-02T10:00:00+05:30"
END = "2026-12-02T11:00:00+05:30"

TIMEZONE = ZoneInfo("Asia/Colombo")

SIMULATED_NOW = datetime(
    2026, 12, 2, 8, 0, 0,
    tzinfo=TIMEZONE,
)


class SimulatedDateTime(datetime):

    @classmethod
    def now(cls, tz=None):

        if tz is None:
            return SIMULATED_NOW.replace(tzinfo=None)

        return SIMULATED_NOW.astimezone(tz)


def main() -> int:

    print("=== POPULATED SCHEDULE VERIFICATION ===")
    print("Google Calendar API: Live")
    print("Calendar operations: Read-only")
    print("Date context: Simulated")
    print("System clock modified: NO")

    try:

        config = load_calendar_config()

        print("Calendar:", config["calendar_name"])
        print("Timezone:", config["timezone"])
        print("Simulated date:", SIMULATED_NOW.date())

        with patch.object(
            calendar_operations,
            "datetime",
            SimulatedDateTime,
        ):

            raw_result = get_today_schedule.invoke({})

        result = json.loads(raw_result)

        if result.get("success") is False:
            raise RuntimeError("Schedule retrieval failed.")

        events = result["events"]

        print("\n=== TEST 1: SCHEDULE TOOL RESPONSE ===")

        response_valid = (
            isinstance(events, list)
            and result["event_count"] == len(events)
        )

        print("Events retrieved:", len(events))
        print(
            "Schedule response:",
            "PASS" if response_valid else "FAIL",
        )

        print("\n=== TEST 2: EXPECTED EVENT RETRIEVAL ===")

        matches = [
            event for event in events
            if event.get("summary") == TITLE
        ]

        event_found = len(matches) == 1

        print("Matching events:", len(matches))
        print(
            "Expected event retrieved:",
            "PASS" if event_found else "FAIL",
        )

        print("\n=== TEST 3: EVENT DETAILS ===")

        correct_details = False

        if event_found:

            event = matches[0]

            actual_start = (
                calendar_operations.parse_datetime(
                    event["start"]
                )
            )

            actual_end = (
                calendar_operations.parse_datetime(
                    event["end"]
                )
            )

            correct_details = (
                actual_start == datetime.fromisoformat(START)
                and actual_end == datetime.fromisoformat(END)
            )

            print("Title:", event["summary"])
            print("Start:", actual_start.isoformat())
            print("End:", actual_end.isoformat())

        print(
            "Event details:",
            "PASS" if correct_details else "FAIL",
        )

        print("\n=== TEST 4: TIMEZONE VERIFICATION ===")

        timezone_correct = (
            result["timezone"] == "Asia/Colombo"
        )

        print(
            "Schedule timezone:",
            "PASS" if timezone_correct else "FAIL",
        )

        checks = [
            response_valid,
            event_found,
            correct_details,
            timezone_correct,
        ]

        passed = sum(checks)

        print("\n=== POPULATED SCHEDULE SUMMARY ===")
        print("Total tests:", len(checks))
        print("Passed:", passed)
        print("Failed:", len(checks) - passed)
        print("Actual API retrieval: YES")
        print("Simulated date context: YES")
        print("Event creation requests: 0")
        print("Event update requests: 0")
        print("Event deletion requests: 0")
        print("Private identifiers displayed: NO")

        print(
            "Populated schedule verification:",
            "PASS" if all(checks) else "FAIL",
        )

        return 0 if all(checks) else 1

    except Exception as error:

        print("Populated schedule verification: FAIL")
        print("Error type:", type(error).__name__)
        print("Sensitive error details suppressed.")

        return 1


if __name__ == "__main__":
    raise SystemExit(main())
