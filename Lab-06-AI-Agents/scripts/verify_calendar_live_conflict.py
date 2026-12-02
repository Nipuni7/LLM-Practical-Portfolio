"""Verify conflict rejection and saved event details."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from cognivex.calendar.calendar_config import (
    load_calendar_config,
)

from cognivex.calendar.google_calendar_auth import (
    get_calendar_service,
)

from cognivex.calendar.calendar_operations import (
    get_events_between,
    check_availability,
)


TITLE = "Cognivex AI - Lab 06 Test Event"
CONFLICT_TITLE = "Cognivex AI - Conflict Test"

DESCRIPTION = (
    "PUSL3205 Lab 06 Part D approval workflow test."
)

START = "2026-12-02T10:00:00+05:30"
END = "2026-12-02T11:00:00+05:30"

CONFLICT_START = "2026-12-02T10:30:00+05:30"
CONFLICT_END = "2026-12-02T11:30:00+05:30"


def main() -> int:

    print("=== LIVE CONFLICT VERIFICATION ===")
    print("Verification mode: Read-only")

    try:
        config = load_calendar_config()

        print("Calendar:", config["calendar_name"])
        print("Timezone:", config["timezone"])

        events = get_events_between(
            START,
            CONFLICT_END,
        )

        original_events = [
            event for event in events
            if event.get("summary") == TITLE
        ]

        rejected_events = [
            event for event in events
            if event.get("summary") == CONFLICT_TITLE
        ]

        original_preserved = len(original_events) == 1
        conflict_absent = len(rejected_events) == 0

        print("\n=== TEST 1: ORIGINAL EVENT PRESERVATION ===")
        print("Matching original events:", len(original_events))
        print(
            "Original event preserved:",
            "PASS" if original_preserved else "FAIL",
        )

        print("\n=== TEST 2: CONFLICTING EVENT ABSENCE ===")
        print("Matching rejected events:", len(rejected_events))
        print(
            "Conflicting event absent:",
            "PASS" if conflict_absent else "FAIL",
        )

        print("\n=== TEST 3: PARTIAL OVERLAP DETECTION ===")

        availability = check_availability(
            CONFLICT_START,
            CONFLICT_END,
        )

        overlap_detected = (
            availability["available"] is False
            and any(
                event.get("summary") == TITLE
                for event in availability["conflicts"]
            )
        )

        print("Available:", availability["available"])
        print("Conflicts:", len(availability["conflicts"]))

        print(
            "Partial overlap detected:",
            "PASS" if overlap_detected else "FAIL",
        )

        print("\n=== TEST 4: SAVED DESCRIPTION ===")

        description_correct = False

        if original_preserved:

            service = get_calendar_service()

            saved_event = service.events().get(
                calendarId=config["calendar_id"],
                eventId=original_events[0]["id"],
                fields="summary,description,status",
            ).execute()

            description_correct = (
                saved_event.get("summary") == TITLE
                and saved_event.get("description") == DESCRIPTION
                and saved_event.get("status") != "cancelled"
            )

        print(
            "Saved description matches:",
            "PASS" if description_correct else "FAIL",
        )

        checks = [
            original_preserved,
            conflict_absent,
            overlap_detected,
            description_correct,
        ]

        passed = sum(checks)

        print("\n=== LIVE CONFLICT TEST SUMMARY ===")
        print("Total tests:", len(checks))
        print("Passed:", passed)
        print("Failed:", len(checks) - passed)
        print("Event creation requests: 0")
        print("Event update requests: 0")
        print("Event deletion requests: 0")
        print("Private identifiers displayed: NO")

        print(
            "Live conflict verification:",
            "PASS" if all(checks) else "FAIL",
        )

        return 0 if all(checks) else 1

    except Exception as error:

        print("Live conflict verification: FAIL")
        print("Error type:", type(error).__name__)
        print("Sensitive error details suppressed.")

        return 1


if __name__ == "__main__":
    raise SystemExit(main())
