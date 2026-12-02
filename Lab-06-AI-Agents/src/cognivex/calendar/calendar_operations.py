
"""Google Calendar operations for Cognivex AI.

PUSL3205 - Lab 06 - Part D

Supports schedule retrieval, availability checking,
and explicitly approved event creation.
"""

from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from googleapiclient.errors import HttpError

from cognivex.calendar.calendar_config import (
    get_calendar_id,
)

from cognivex.calendar.google_calendar_auth import (
    get_calendar_service,
)


TIMEZONE_NAME = "Asia/Colombo"
TIMEZONE = ZoneInfo(TIMEZONE_NAME)


def parse_datetime(value: str) -> datetime:
    """Parse an ISO datetime and normalize to Sri Lanka time."""

    parsed = datetime.fromisoformat(
        value.replace("Z", "+00:00")
    )

    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=TIMEZONE)

    return parsed.astimezone(TIMEZONE)


def validate_time_range(
    start_time: str,
    end_time: str,
) -> tuple[datetime, datetime]:
    """Validate and normalize an event time interval."""

    start = parse_datetime(start_time)
    end = parse_datetime(end_time)

    if end <= start:
        raise ValueError(
            "End time must be later than start time."
        )

    return start, end


def get_events_between(
    start_time: str,
    end_time: str,
) -> list[dict]:
    """Retrieve events overlapping a specified interval."""

    start, end = validate_time_range(
        start_time,
        end_time,
    )

    calendar_id = get_calendar_id()
    service = get_calendar_service()
    events = []
    page_token = None

    try:
        while True:
            response = service.events().list(
                calendarId=calendar_id,
                timeMin=start.isoformat(),
                timeMax=end.isoformat(),
                singleEvents=True,
                orderBy="startTime",
                maxResults=250,
                pageToken=page_token,
            ).execute()

            for event in response.get("items", []):
                event_start = event.get("start", {})
                event_end = event.get("end", {})

                events.append(
                    {
                        "id": event.get("id"),
                        "summary": event.get(
                            "summary",
                            "Untitled event",
                        ),
                        "start": event_start.get(
                            "dateTime",
                            event_start.get("date"),
                        ),
                        "end": event_end.get(
                            "dateTime",
                            event_end.get("date"),
                        ),
                        "status": event.get("status"),
                        "transparency": event.get(
                            "transparency",
                            "opaque",
                        ),
                    }
                )

            page_token = response.get("nextPageToken")

            if not page_token:
                break

    except HttpError as error:
        raise RuntimeError(
            "Google Calendar event retrieval failed: "
            f"HTTP {error.resp.status}"
        ) from error

    return events


def get_todays_events() -> list[dict]:
    """Retrieve today's Google Calendar events."""

    now = datetime.now(TIMEZONE)

    start_of_day = now.replace(
        hour=0,
        minute=0,
        second=0,
        microsecond=0,
    )

    end_of_day = start_of_day + timedelta(days=1)

    return get_events_between(
        start_of_day.isoformat(),
        end_of_day.isoformat(),
    )


def check_availability(
    start_time: str,
    end_time: str,
) -> dict:
    """Check for busy events during a proposed time interval."""

    start, end = validate_time_range(
        start_time,
        end_time,
    )

    events = get_events_between(
        start.isoformat(),
        end.isoformat(),
    )

    conflicts = [
        event
        for event in events
        if (
            event["status"] != "cancelled"
            and event["transparency"] != "transparent"
        )
    ]

    return {
        "available": len(conflicts) == 0,
        "start": start.isoformat(),
        "end": end.isoformat(),
        "conflicts": conflicts,
    }


def create_calendar_event(
    title: str,
    start_time: str,
    end_time: str,
    description: str = "",
    confirmed: bool = False,
) -> dict:
    """Create an event only after explicit user confirmation."""

    if not confirmed:
        return {
            "created": False,
            "message": (
                "Event creation requires explicit "
                "user confirmation."
            ),
        }

    if not title.strip():
        raise ValueError(
            "Event title cannot be empty."
        )

    start, end = validate_time_range(
        start_time,
        end_time,
    )

    availability = check_availability(
        start.isoformat(),
        end.isoformat(),
    )

    if not availability["available"]:
        return {
            "created": False,
            "message": (
                "Event not created because the "
                "requested time overlaps an existing event."
            ),
            "conflicts": availability["conflicts"],
        }

    calendar_id = get_calendar_id()
    service = get_calendar_service()

    event_body = {
        "summary": title.strip(),
        "description": description,
        "start": {
            "dateTime": start.isoformat(),
            "timeZone": TIMEZONE_NAME,
        },
        "end": {
            "dateTime": end.isoformat(),
            "timeZone": TIMEZONE_NAME,
        },
    }

    try:
        created_event = service.events().insert(
            calendarId=calendar_id,
            body=event_body,
        ).execute()

    except HttpError as error:
        raise RuntimeError(
            "Google Calendar event creation failed: "
            f"HTTP {error.resp.status}"
        ) from error

    return {
        "created": True,
        "id": created_event.get("id"),
        "title": created_event.get("summary"),
        "start": created_event.get("start"),
        "end": created_event.get("end"),
        "link": created_event.get("htmlLink"),
    }


def print_todays_schedule() -> None:
    """Display today's Google Calendar schedule."""

    events = get_todays_events()

    print("\n=== TODAY'S GOOGLE CALENDAR SCHEDULE ===")

    if not events:
        print("No events scheduled for today.")
        return

    for index, event in enumerate(events, start=1):
        print(f"\nEvent {index}")
        print(f"Title: {event['summary']}")
        print(f"Start: {event['start']}")
        print(f"End: {event['end']}")
        print(f"Status: {event['status']}")


if __name__ == "__main__":
    print_todays_schedule()
