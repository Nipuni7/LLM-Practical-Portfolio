"""Verify live schedule retrieval and availability checking."""

import sys
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from cognivex.calendar.calendar_config import (
    load_calendar_config,
)

from cognivex.calendar.calendar_operations import (
    get_todays_events,
    check_availability,
)


def main() -> int:
    print("=== LIVE CALENDAR SCHEDULE TEST ===")
    print("Verification mode: Read-only")

    try:
        config = load_calendar_config()
        timezone = ZoneInfo(config["timezone"])
        now = datetime.now(timezone)

        print("Calendar:", config["calendar_name"])
        print("Timezone:", config["timezone"])
        print("Local date:", now.date().isoformat())

        print("\n=== TEST 1: TODAY'S SCHEDULE ===")

        events = get_todays_events()

        if not isinstance(events, list):
            raise TypeError("Unexpected schedule response.")

        print("Schedule retrieval: PASS")
        print("Events retrieved:", len(events))

        if not events:
            print("No events scheduled for today.")
        else:
            print("Event details suppressed for privacy.")

        print("\n=== TEST 2: LIVE AVAILABILITY CHECK ===")

        start = (
            now + timedelta(days=1)
        ).replace(
            hour=10,
            minute=0,
            second=0,
            microsecond=0,
        )

        end = start + timedelta(hours=1)

        availability = check_availability(
            start.isoformat(),
            end.isoformat(),
        )

        checks = [
            isinstance(availability["available"], bool),
            isinstance(availability["conflicts"], list),
            availability["start"] == start.isoformat(),
            availability["end"] == end.isoformat(),
            availability["available"]
            == (len(availability["conflicts"]) == 0),
        ]

        availability_passed = all(checks)

        print("Requested start:", start.isoformat())
        print("Requested end:", end.isoformat())
        print("Available:", availability["available"])
        print("Conflicts:", len(availability["conflicts"]))

        print(
            "Availability verification:",
            "PASS" if availability_passed else "FAIL",
        )

        print("\n=== LIVE SCHEDULE TEST SUMMARY ===")

        print("Total tests: 2")
        print("Passed:", 1 + int(availability_passed))
        print("Failed:", int(not availability_passed))
        print("Event creation requests: 0")
        print("Event update requests: 0")
        print("Event deletion requests: 0")
        print("Private Calendar ID displayed: NO")
        print("OAuth credential values displayed: NO")

        print(
            "Live schedule verification:",
            "PASS" if availability_passed else "FAIL",
        )

        return 0 if availability_passed else 1

    except Exception as error:
        print("Live schedule verification: FAIL")
        print("Error type:", type(error).__name__)
        print("Sensitive error details suppressed.")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
