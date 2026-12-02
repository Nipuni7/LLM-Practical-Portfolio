"""Verify private calendar configuration validation."""

import hashlib
import json
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from cognivex.calendar import calendar_config


def main() -> int:
    original_path = calendar_config.CONFIG_PATH

    original_hash = hashlib.sha256(
        original_path.read_bytes()
    ).hexdigest()

    valid_config = {
        "calendar_name": "Cognivex AI - Lab 06 Test",
        "calendar_id": "synthetic-test@group.calendar.google.com",
        "timezone": "Asia/Colombo",
        "environment": "testing",
    }

    results = []

    def record(name, passed):
        results.append(passed)
        print(f"{'PASS' if passed else 'FAIL'} | {name}")

    print("=== CALENDAR CONFIGURATION TESTS ===")
    print("Test data: Synthetic")
    print("Google API requests: None")
    print()

    with tempfile.TemporaryDirectory() as directory:
        test_path = Path(directory) / "calendar_config.json"

        def write_config(config):
            test_path.write_text(
                json.dumps(config),
                encoding="utf-8",
            )

        def expect_rejection(name, config, expected_error):
            write_config(config)

            try:
                calendar_config.load_calendar_config()
            except expected_error:
                record(name, True)
            except Exception:
                record(name, False)
            else:
                record(name, False)

        with patch.object(
            calendar_config,
            "CONFIG_PATH",
            test_path,
        ):
            write_config(valid_config)

            record(
                "Valid configuration accepted",
                calendar_config.load_calendar_config()
                == valid_config,
            )

            record(
                "Configured calendar ID returned",
                calendar_config.get_calendar_id()
                == valid_config["calendar_id"],
            )

            expect_rejection(
                "Primary calendar rejected",
                {**valid_config, "calendar_id": "primary"},
                ValueError,
            )

            expect_rejection(
                "Personal email calendar rejected",
                {
                    **valid_config,
                    "calendar_id": "example@example.com",
                },
                ValueError,
            )

            expect_rejection(
                "Empty calendar ID rejected",
                {**valid_config, "calendar_id": ""},
                ValueError,
            )

            expect_rejection(
                "Invalid calendar ID type rejected",
                {**valid_config, "calendar_id": 123},
                ValueError,
            )

            missing_id = valid_config.copy()
            missing_id.pop("calendar_id")

            expect_rejection(
                "Missing calendar ID rejected",
                missing_id,
                ValueError,
            )

            expect_rejection(
                "Unexpected calendar name rejected",
                {**valid_config, "calendar_name": "Other"},
                ValueError,
            )

            expect_rejection(
                "Incorrect timezone rejected",
                {**valid_config, "timezone": "UTC"},
                ValueError,
            )

            expect_rejection(
                "Production environment rejected",
                {**valid_config, "environment": "production"},
                ValueError,
            )

            expect_rejection(
                "Non-object JSON rejected",
                ["invalid", "configuration"],
                ValueError,
            )

            test_path.write_text(
                "{invalid json",
                encoding="utf-8",
            )

            try:
                calendar_config.load_calendar_config()
            except RuntimeError:
                record("Malformed JSON rejected", True)
            else:
                record("Malformed JSON rejected", False)

            test_path.unlink()

            try:
                calendar_config.get_calendar_id()
            except FileNotFoundError:
                record(
                    "Missing configuration rejected without fallback",
                    True,
                )
            else:
                record(
                    "Missing configuration rejected without fallback",
                    False,
                )

    final_hash = hashlib.sha256(
        original_path.read_bytes()
    ).hexdigest()

    record(
        "Temporary test directory cleaned up",
        not Path(directory).exists(),
    )

    record(
        "Original private configuration unchanged",
        original_hash == final_hash,
    )

    record(
        "Original configuration path restored",
        calendar_config.CONFIG_PATH == original_path,
    )

    passed = sum(results)
    total = len(results)

    print("\n=== TEST SUMMARY ===")
    print("Total checks:", total)
    print("Passed:", passed)
    print("Failed:", total - passed)
    print("Private Calendar ID displayed: NO")
    print("Google API requests executed: NO")

    print(
        "Configuration verification:",
        "PASS" if all(results) else "FAIL",
    )

    return 0 if all(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
