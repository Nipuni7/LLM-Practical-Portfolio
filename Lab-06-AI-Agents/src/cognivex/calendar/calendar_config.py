"""Private test calendar configuration for Cognivex AI."""

import json
import re
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[3]

CONFIG_PATH = (
    PROJECT_ROOT
    / "config"
    / "private"
    / "calendar_config.json"
)

EXPECTED_NAME = "Cognivex AI - Lab 06 Test"
EXPECTED_TIMEZONE = "Asia/Colombo"


def load_calendar_config() -> dict:
    """Load and validate the dedicated test calendar configuration."""

    if not CONFIG_PATH.is_file():
        raise FileNotFoundError(
            "Private calendar configuration is missing."
        )

    try:
        config = json.loads(
            CONFIG_PATH.read_text(encoding="utf-8-sig")
        )
    except (OSError, ValueError):
        raise RuntimeError(
            "Private calendar configuration could not be loaded."
        ) from None

    if not isinstance(config, dict):
        raise ValueError(
            "Calendar configuration must be a JSON object."
        )

    calendar_id = config.get("calendar_id")

    if not isinstance(calendar_id, str):
        raise ValueError("Calendar ID is missing or invalid.")

    if not re.fullmatch(
        r"[^@\s]+@group\.calendar\.google\.com",
        calendar_id,
    ):
        raise ValueError(
            "Only a dedicated secondary calendar is permitted."
        )

    if config.get("calendar_name") != EXPECTED_NAME:
        raise ValueError("Unexpected test calendar name.")

    if config.get("timezone") != EXPECTED_TIMEZONE:
        raise ValueError("Unexpected calendar timezone.")

    if config.get("environment") != "testing":
        raise ValueError("Only the testing environment is permitted.")

    return config


def get_calendar_id() -> str:
    """Return the validated test calendar ID without a fallback."""

    return load_calendar_config()["calendar_id"]
