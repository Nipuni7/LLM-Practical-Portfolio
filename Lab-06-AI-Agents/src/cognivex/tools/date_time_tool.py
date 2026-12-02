
"""Date and Time Tool for Cognivex AI.

PUSL3205 - Lab 06 - Part A
Retrieves the current local date and time.
"""

from datetime import datetime

from langchain_core.tools import tool


@tool
def get_current_datetime() -> str:
    """Get the current local date, day, and time."""
    now = datetime.now().astimezone()

    return (
        f"Date: {now.strftime('%Y-%m-%d')}\n"
        f"Day: {now.strftime('%A')}\n"
        f"Time: {now.strftime('%I:%M:%S %p')}\n"
        f"Timezone: {now.strftime('%Z %z')}"
    )


if __name__ == "__main__":
    print(get_current_datetime.invoke({}))
