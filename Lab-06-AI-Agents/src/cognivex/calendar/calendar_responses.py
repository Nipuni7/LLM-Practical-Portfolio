"""Grounded Calendar responses for Cognivex AI.

PUSL3205 - Lab 06 - Part D.

Formats read-only Calendar tool results without exposing
private event identifiers or relying on generated facts.
"""

import json

from cognivex.tools.calendar_tools import (
    get_today_schedule,
    check_calendar_availability,
)


def parse_tool_response(raw_result: str) -> dict:
    """Validate the JSON response returned by a Calendar tool."""

    result = json.loads(raw_result)

    if not isinstance(result, dict):
        raise ValueError("Invalid Calendar response.")

    if result.get("success") is False:
        raise RuntimeError("Calendar tool request failed.")

    return result


def format_event(event: dict) -> str:
    """Display only the event fields needed by the user."""

    title = event.get("summary") or "Untitled event"
    start = event["start"]
    end = event["end"]

    return (
        f"- {title}\n"
        f"  Start: {start}\n"
        f"  End: {end}"
    )


def get_schedule_response() -> str:
    """Return today's schedule using actual Calendar data."""

    try:
        result = parse_tool_response(
            get_today_schedule.invoke({})
        )

        events = result["events"]

        if not isinstance(events, list):
            raise ValueError("Invalid event list.")

        if result["event_count"] != len(events):
            raise ValueError("Inconsistent event count.")

        if result["timezone"] != "Asia/Colombo":
            raise ValueError("Unexpected Calendar timezone.")

        header = (
            "Calendar: Cognivex AI - Lab 06 Test\n"
            "Timezone: Asia/Colombo"
        )

        if not events:
            return (
                header
                + "\nNo events scheduled for today."
            )

        event_lines = [
            format_event(event)
            for event in events
        ]

        return (
            header
            + f"\nToday's events: {len(events)}\n\n"
            + "\n\n".join(event_lines)
        )

    except Exception as error:
        return (
            "Unable to retrieve today's schedule. "
            f"Error type: {type(error).__name__}."
        )


def get_availability_response(
    start_time: str,
    end_time: str,
) -> str:
    """Return availability using the actual tool response."""

    try:
        result = parse_tool_response(
            check_calendar_availability.invoke(
                {
                    "start_time": start_time,
                    "end_time": end_time,
                }
            )
        )

        available = result["available"]
        conflicts = result["conflicts"]

        if not isinstance(available, bool):
            raise ValueError("Invalid availability status.")

        if not isinstance(conflicts, list):
            raise ValueError("Invalid conflict list.")

        if available != (len(conflicts) == 0):
            raise ValueError("Inconsistent availability result.")

        header = (
            "Calendar: Cognivex AI - Lab 06 Test\n"
            "Timezone: Asia/Colombo\n"
            f"Start: {result['start']}\n"
            f"End: {result['end']}"
        )

        if available:
            return (
                header
                + "\nAvailability: FREE"
                + "\nNo conflicting events."
            )

        conflict_lines = [
            format_event(event)
            for event in conflicts
        ]

        return (
            header
            + "\nAvailability: BUSY"
            + f"\nConflicting events: {len(conflicts)}\n\n"
            + "\n\n".join(conflict_lines)
        )

    except Exception as error:
        return (
            "Unable to check Calendar availability. "
            f"Error type: {type(error).__name__}."
        )
