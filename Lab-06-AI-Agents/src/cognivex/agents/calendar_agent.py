"""Combined university and Calendar assistant for Cognivex AI.

PUSL3205 - Lab 06 - Part D.

Reuses the existing Calculator, Memory and RAG agent.
Calendar reads use grounded responses, while event creation
requires a separate, explicit human approval workflow.
"""

import re

from datetime import datetime

from cognivex.agents.rag_agent import (
    run_agent as run_university_agent,
)

from cognivex.calendar.calendar_responses import (
    get_schedule_response,
    get_availability_response,
)

from cognivex.calendar.approved_event_workflow import (
    run_approved_event_workflow,
)


ISO_DATETIME_PATTERN = (
    r"\d{4}-\d{2}-\d{2}T"
    r"\d{2}:\d{2}:\d{2}"
    r"(?:Z|[+-]\d{2}:\d{2})"
)

CALENDAR_GUIDANCE = (
    "Supported Calendar requests:\n"
    "- Show today's schedule\n"
    "- Check availability from "
    "2026-12-02T10:00:00+05:30 to "
    "2026-12-02T11:00:00+05:30\n"
    "- /create-event"
)


def classify_request(user_request: str) -> str:
    """Route supported Calendar requests conservatively."""

    request = user_request.strip().casefold()

    if not request:
        return "empty"

    if request == "/create-event":
        return "creation_command"

    if request.startswith("/"):
        return "unsupported_command"

    calendar_context = bool(
        re.search(
            r"\b(calendar|event|events|appointment|"
            r"meeting|schedule|booking)\b",
            request,
        )
    )

    write_intent = bool(
        re.search(
            r"\b(create|add|book|schedule|cancel|delete|"
            r"remove|edit|update|reschedule|modify)\b",
            request,
        )
    )

    # Recognise supported schedule questions first.
    schedule_patterns = (
        r"(?:please\s+)?(?:show|list|get|display)"
        r"\s+(?:me\s+)?(?:my\s+)?"
        r"(?:today's|todays)\s+"
        r"(?:calendar\s+)?(?:schedule|events)\s*[?.]?",

        r"what(?:'s| is)\s+(?:on\s+)?"
        r"(?:my\s+)?(?:calendar|schedule)"
        r"\s+today\s*[?.]?",

        r"what\s+(?:events|appointments|meetings)"
        r"\s+do\s+i\s+have\s+today\s*[?.]?",
    )

    if any(
        re.fullmatch(pattern, request)
        for pattern in schedule_patterns
    ):
        return "schedule"

    # Calendar writes are never delegated to the LLM.
    if calendar_context and write_intent:

        if re.search(
            r"\b(cancel|delete|remove|edit|update|"
            r"reschedule|modify)\b",
            request,
        ):
            return "unsupported_write"

        return "creation_request"

    availability_intent = bool(
        re.search(
            r"\b(check\s+(?:calendar\s+)?availability|"
            r"am\s+i\s+(?:free|available|busy)|"
            r"is\s+my\s+calendar\s+free)\b",
            request,
        )
    )

    if availability_intent:
        return "availability"

    if calendar_context and re.search(
        r"\b(my calendar|google calendar|"
        r"my schedule|my events|my appointments)\b",
        request,
    ):
        return "calendar_clarification"

    return "university"


def run_calendar_agent(user_request: str) -> str:
    """Execute a supported request without automatic writes."""

    user_request = user_request.strip()
    route = classify_request(user_request)

    print(f"[DEBUG] Request route: {route}")

    if route == "empty":
        return "Please enter a question."

    if route == "schedule":
        return get_schedule_response()

    if route == "availability":

        pattern = (
            r"(?:please\s+)?"
            r"(?:check\s+(?:calendar\s+)?availability|"
            r"am\s+i\s+(?:free|available|busy)|"
            r"is\s+my\s+calendar\s+free)"
            r"\s+from\s+"
            f"({ISO_DATETIME_PATTERN})"
            r"\s+to\s+"
            f"({ISO_DATETIME_PATTERN})"
            r"\s*[?.]?"
        )

        match = re.fullmatch(
            pattern,
            user_request,
            flags=re.IGNORECASE,
        )

        if not match:
            return (
                "Please provide one explicit start and end "
                "datetime using ISO 8601 with timezone.\n"
                + CALENDAR_GUIDANCE
            )

        start_time, end_time = match.groups()

        try:
            start = datetime.fromisoformat(start_time)
            end = datetime.fromisoformat(end_time)

            if end <= start:
                return "End time must be later than start time."

        except ValueError:
            return "Please provide valid ISO 8601 datetimes."

        return get_availability_response(
            start_time,
            end_time,
        )

    if route in {
        "creation_request",
        "creation_command",
    }:
        return (
            "Event creation requires explicit human approval. "
            "Enter /create-event in the interactive interface "
            "to review and approve an event."
        )

    if route == "unsupported_write":
        return (
            "Editing, deleting and cancelling Calendar events "
            "are not supported by this agent."
        )

    if route in {
        "calendar_clarification",
        "unsupported_command",
    }:
        return CALENDAR_GUIDANCE

    # Reuse Part C rather than duplicating its agent logic.
    return run_university_agent(user_request)


def main() -> None:
    """Start the combined interactive assistant."""

    print("=" * 60)
    print("COGNIVEX AI - COMBINED UNIVERSITY ASSISTANT")
    print("PUSL3205 - LAB 06 - PART D")
    print("=" * 60)

    print("\nAvailable capabilities:")
    print("- Calculator")
    print("- Persistent SQLite conversation memory")
    print("- University RAG search")
    print("- Today's Google Calendar schedule")
    print("- Google Calendar availability checking")
    print("- Human-approved event creation")

    print("\n" + CALENDAR_GUIDANCE)
    print("\nType 'exit' or 'quit' to stop.")

    while True:

        try:
            user_request = input("\nYou: ").strip()

            if user_request.casefold() in {"exit", "quit"}:
                print("\nCognivex AI: Goodbye!")
                break

            if not user_request:
                continue

            # Only a direct user command opens the write workflow.
            if user_request == "/create-event":
                run_approved_event_workflow()
                continue

            answer = run_calendar_agent(user_request)

            print(f"\nCognivex AI: {answer}")

        except (KeyboardInterrupt, EOFError):
            print("\nCognivex AI: Session ended.")
            break

        except Exception as error:
            print("\nAgent error:", type(error).__name__)


if __name__ == "__main__":
    main()
