"""Independently verify the approved Google Calendar event."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from cognivex.calendar.calendar_config import (
    load_calendar_config,
)

from cognivex.calendar.calendar_operations import (
    get_events_between,
    check_availability,
    parse_datetime,
)


TITLE = "Cognivex AI - Lab 06 Test Event"
START = "2026-12-02T10:00:00+05:30"
END = "2026-12-02T11:00:00+05:30"


def main() -> int:

    print("=== LIVE CREATED EVENT VERIFICATION ===")
    print("Verification mode: Read-only")

    try:
        config = load_calendar_config()

        print("Calendar:", config["calendar_name"])
        print("Timezone:", config["timezone"])

        events = get_events_between(START, END)

        matches = [
            event for event in events
            if event.get("summary") == TITLE
        ]

        print("\n=== TEST 1: EVENT EXISTENCE ===")

        exists = len(matches) >= 1

        print("Matching events:", len(matches))

        print(
            "Approved event exists:",
            "PASS" if exists else "FAIL",
        )

        print("\n=== TEST 2: DUPLICATE CHECK ===")

        unique = len(matches) == 1

        print(
            "Exactly one matching event:",
            "PASS" if unique else "FAIL",
        )

        print("\n=== TEST 3: EVENT TIME VERIFICATION ===")

        correct_time = False

        if unique:

            event = matches[0]

            actual_start = parse_datetime(event["start"])
            actual_end = parse_datetime(event["end"])

            correct_time = (
                actual_start == parse_datetime(START)
                and actual_end == parse_datetime(END)
            )

            print("Title:", event["summary"])
            print("Start:", actual_start.isoformat())
            print("End:", actual_end.isoformat())

        print(
            "Event interval verification:",
            "PASS" if correct_time else "FAIL",
        )

        print("\n=== TEST 4: OCCUPIED INTERVAL CHECK ===")

        availability = check_availability(START, END)

        occupied = (
            availability["available"] is False
            and len(availability["conflicts"]) >= 1
        )

        print("Available:", availability["available"])
        print("Conflicts:", len(availability["conflicts"]))

        print(
            "Booked interval detected:",
            "PASS" if occupied else "FAIL",
        )

        checks = [
            exists,
            unique,
            correct_time,
            occupied,
        ]

        passed = sum(checks)

        print("\n=== LIVE EVENT VERIFICATION SUMMARY ===")

        print("Total tests:", len(checks))
        print("Passed:", passed)
        print("Failed:", len(checks) - passed)
        print("Event creation requests: 0")
        print("Event update requests: 0")
        print("Event deletion requests: 0")
        print("Private identifiers displayed: NO")

        print(
            "Live event verification:",
            "PASS" if all(checks) else "FAIL",
        )

        return 0 if all(checks) else 1

    except Exception as error:

        print("Live event verification: FAIL")
        print("Error type:", type(error).__name__)
        print("Sensitive error details suppressed.")

        return 1


if __name__ == "__main__":
    raise SystemExit(main())
