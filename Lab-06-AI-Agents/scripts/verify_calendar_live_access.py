"""Verify live access to the dedicated Google test calendar."""

import sys
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from googleapiclient.errors import HttpError

from cognivex.calendar.calendar_config import (
    load_calendar_config,
)

from cognivex.calendar.google_calendar_auth import (
    get_calendar_service,
)


def main() -> int:
    print("=== LIVE GOOGLE CALENDAR VERIFICATION ===")
    print("Verification mode: Read-only")
    print("Environment: Testing")

    try:
        config = load_calendar_config()

        print("\nPrivate configuration: PASS")

        service = get_calendar_service()

        print("OAuth service initialization: PASS")

        timezone = ZoneInfo(config["timezone"])
        now = datetime.now(timezone)

        start = now.replace(
            hour=0,
            minute=0,
            second=0,
            microsecond=0,
        )

        end = start + timedelta(days=1)

        response = service.events().list(
            calendarId=config["calendar_id"],
            timeMin=start.isoformat(),
            timeMax=end.isoformat(),
            singleEvents=True,
            orderBy="startTime",
            maxResults=1,
            fields="summary,timeZone,accessRole",
        ).execute()

        print("Authenticated Google API request: PASS")

        actual_name = response.get("summary")
        actual_timezone = response.get("timeZone")
        access_role = response.get("accessRole")

        name_matches = (
            actual_name == config["calendar_name"]
        )

        timezone_matches = (
            actual_timezone == config["timezone"]
        )

        write_access = access_role in {
            "owner",
            "writer",
        }

        print("\n=== CALENDAR IDENTITY CHECK ===")

        print(
            "Calendar name verification:",
            "PASS" if name_matches else "FAIL",
        )

        if name_matches:
            print("Calendar name:", actual_name)

        print(
            "Calendar timezone verification:",
            "PASS" if timezone_matches else "FAIL",
        )

        if timezone_matches:
            print("Calendar timezone:", actual_timezone)

        print("Calendar access role:", access_role)

        print(
            "Calendar write permission:",
            "AVAILABLE" if write_access else "UNAVAILABLE",
        )

        passed = all([
            name_matches,
            timezone_matches,
            write_access,
        ])

        print("\n=== LIVE VERIFICATION SUMMARY ===")

        print("Google API connection: PASS")
        print("Event creation requests: 0")
        print("Event update requests: 0")
        print("Event deletion requests: 0")
        print("Private Calendar ID displayed: NO")
        print("OAuth credential values displayed: NO")

        print(
            "Live calendar verification:",
            "PASS" if passed else "FAIL",
        )

        return 0 if passed else 1

    except HttpError as error:
        print("\nGoogle Calendar API request: FAIL")
        print("HTTP status:", error.resp.status)
        print("Live calendar verification: FAIL")
        return 1

    except Exception as error:
        print("\nLive verification: FAIL")
        print("Error type:", type(error).__name__)
        print("Sensitive error details suppressed.")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
