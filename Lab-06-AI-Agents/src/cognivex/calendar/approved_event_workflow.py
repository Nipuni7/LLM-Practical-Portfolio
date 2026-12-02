
"""User-approved Calendar event creation workflow.

PUSL3205 - Lab 06 - Part D.
"""

from cognivex.calendar.calendar_config import (
    load_calendar_config,
)

from cognivex.calendar.calendar_operations import (
    check_availability,
    create_calendar_event,
)


def run_approved_event_workflow() -> None:
    """Create an event only after terminal confirmation."""

    print("\n=== COGNIVEX AI: CREATE CALENDAR EVENT ===")

    title = input("Event title: ").strip()
    start = input(
        "Start (YYYY-MM-DDTHH:MM:SS+05:30): "
    ).strip()
    end = input(
        "End (YYYY-MM-DDTHH:MM:SS+05:30): "
    ).strip()
    description = input("Description (optional): ").strip()

    if not title:
        print("Cancelled: Event title is required.")
        return

    try:
        config = load_calendar_config()
        availability = check_availability(start, end)

        if not availability["available"]:
            print("Cancelled: The requested time is busy.")
            return

        print("\n=== REVIEW EVENT ===")
        print("Calendar:", config["calendar_name"])
        print("Timezone:", config["timezone"])
        print("Title:", title)
        print("Start:", availability["start"])
        print("End:", availability["end"])
        print("Description:", description)

        approval = input(
            "\nCreate this Google Calendar event? "
            "Type YES to approve: "
        ).strip()

        if approval != "YES":
            print("Cancelled: Approval was not provided.")
            return

        result = create_calendar_event(
            title=title,
            start_time=availability["start"],
            end_time=availability["end"],
            description=description,
            confirmed=True,
        )

        if result["created"]:
            print("\nSUCCESS: Calendar event created.")
            print("Title:", result["title"])
            print("Start:", result["start"])
            print("End:", result["end"])
            print("Private event identifiers: HIDDEN")
        else:
            print("\nEvent not created.")
            print(result["message"])

    except (KeyboardInterrupt, EOFError):
        print("Calendar workflow interrupted. Verify the calendar before retrying.")

    except Exception as error:
        print(
            "Calendar operation failed:",
            type(error).__name__,
        )


if __name__ == "__main__":
    run_approved_event_workflow()
