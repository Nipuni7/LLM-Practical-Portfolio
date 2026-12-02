"""Verify calendar state after a rejected event request."""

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
)


TITLE = "Cognivex AI - Lab 06 Test Event"
START = "2026-12-02T10:00:00+05:30"
END = "2026-12-02T11:00:00+05:30"


def main() -> int:

    print("=== LIVE REJECTION VERIFICATION ===")
    print("Verification mode: Read-only")

    try:
        config = load_calendar_config()

        print("Calendar:", config["calendar_name"])
        print("Timezone:", config["timezone"])
        print("Rejected event title:", TITLE)
        print("Requested start:", START)
        print("Requested end:", END)

        events = get_events_between(START, END)

        matching_events = [
            event for event in events
            if event.get("summary") == TITLE
        ]

        event_absent = len(matching_events) == 0

        print("\n=== TEST 1: REJECTED EVENT ABSENCE ===")

        print("Events in requested interval:", len(events))
        print("Matching rejected events:", len(matching_events))

        print(
            "Rejected event absent:",
            "PASS" if event_absent else "FAIL",
        )

        availability = check_availability(START, END)

        interval_free = (
            availability["available"] is True
            and len(availability["conflicts"]) == 0
        )

        print("\n=== TEST 2: INTERVAL AVAILABILITY ===")

        print("Available:", availability["available"])
        print("Conflicts:", len(availability["conflicts"]))

        print(
            "Requested interval remains free:",
            "PASS" if interval_free else "FAIL",
        )

        passed = int(event_absent) + int(interval_free)

        print("\n=== REJECTION VERIFICATION SUMMARY ===")

        print("Total tests: 2")
        print("Passed:", passed)
        print("Failed:", 2 - passed)
        print("Event creation requests: 0")
        print("Event update requests: 0")
        print("Event deletion requests: 0")
        print("Private identifiers displayed: NO")

        print(
            "Live rejection verification:",
            "PASS" if passed == 2 else "FAIL",
        )

        return 0 if passed == 2 else 1

    except Exception as error:

        print("Live rejection verification: FAIL")
        print("Error type:", type(error).__name__)
        print("Sensitive error details suppressed.")

        return 1


if __name__ == "__main__":
    raise SystemExit(main())
