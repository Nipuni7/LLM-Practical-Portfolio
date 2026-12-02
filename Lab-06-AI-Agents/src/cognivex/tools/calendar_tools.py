
"""Read-only Google Calendar tools for Cognivex AI.

PUSL3205 - Lab 06 - Part D

Exposes calendar schedule and availability functions
to LangChain agents without granting event creation.
"""

import json

from langchain_core.tools import tool

from cognivex.calendar.calendar_operations import (
    get_todays_events,
    check_availability,
)


@tool
def get_today_schedule() -> str:
    """Get today's Google Calendar schedule in Sri Lanka time."""

    try:
        events = get_todays_events()

        return json.dumps(
            {
                "event_count": len(events),
                "events": events,
                "timezone": "Asia/Colombo",
            },
            ensure_ascii=False,
        )

    except Exception as error:
        return json.dumps(
            {
                "success": False,
                "error": type(error).__name__,
                "message": "Unable to retrieve today's schedule.",
            }
        )


@tool
def check_calendar_availability(
    start_time: str,
    end_time: str,
) -> str:
    """Check availability in the configured test Google Calendar.

    Args:
        start_time: ISO 8601 datetime, e.g. 2026-11-21T10:00:00+05:30.
        end_time: ISO 8601 datetime, e.g. 2026-11-21T11:00:00+05:30.
    """

    try:
        result = check_availability(
            start_time=start_time,
            end_time=end_time,
        )

        return json.dumps(
            {
                "success": True,
                **result,
            },
            ensure_ascii=False,
        )

    except ValueError as error:
        return json.dumps(
            {
                "success": False,
                "error": "Invalid time range",
                "message": str(error),
            }
        )

    except Exception as error:
        return json.dumps(
            {
                "success": False,
                "error": type(error).__name__,
                "message": "Unable to check calendar availability.",
            }
        )
