"""Verify human approval before calendar event creation."""

import importlib
import io
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"

sys.path.insert(0, str(SRC))

matches = list(SRC.rglob("approved_event_workflow.py"))

if len(matches) != 1:
    raise RuntimeError("Expected exactly one approval workflow.")

module_name = ".".join(
    matches[0].relative_to(SRC).with_suffix("").parts
)

workflow = importlib.import_module(module_name)


START = "2030-01-15T10:00:00+05:30"
END = "2030-01-15T11:00:00+05:30"

TITLE = "Synthetic study session"
DESCRIPTION = "Synthetic approval test"

CONFIG = {
    "calendar_name": "Cognivex AI - Lab 06 Test",
    "calendar_id": "synthetic@group.calendar.google.com",
    "timezone": "Asia/Colombo",
    "environment": "testing",
}

AVAILABLE = {
    "available": True,
    "start": START,
    "end": END,
    "conflicts": [],
}

CREATED = {
    "created": True,
    "id": "synthetic-private-event-id",
    "title": TITLE,
    "start": {"dateTime": START},
    "end": {"dateTime": END},
    "link": "https://example.invalid/private-event",
}


class CalendarApprovalTests(unittest.TestCase):

    def setUp(self):

        config_patch = patch.object(
            workflow,
            "load_calendar_config",
            return_value=CONFIG,
        )

        availability_patch = patch.object(
            workflow,
            "check_availability",
            return_value=AVAILABLE,
        )

        creation_patch = patch.object(
            workflow,
            "create_calendar_event",
            return_value=CREATED,
        )

        self.config = config_patch.start()
        self.availability = availability_patch.start()
        self.creation = creation_patch.start()

        self.addCleanup(config_patch.stop)
        self.addCleanup(availability_patch.stop)
        self.addCleanup(creation_patch.stop)

    def execute_workflow(self, inputs):

        output = io.StringIO()

        with patch("builtins.input", side_effect=inputs):
            with redirect_stdout(output):
                workflow.run_approved_event_workflow()

        return output.getvalue()

    def standard_inputs(self, approval):

        return [
            TITLE,
            START,
            END,
            DESCRIPTION,
            approval,
        ]

    def test_01_explicit_yes_allows_creation(self):

        output = self.execute_workflow(
            self.standard_inputs("YES")
        )

        self.creation.assert_called_once_with(
            title=TITLE,
            start_time=START,
            end_time=END,
            description=DESCRIPTION,
            confirmed=True,
        )

        self.assertIn(
            "SUCCESS: Calendar event created.",
            output,
        )

    def test_02_no_rejects_creation(self):

        output = self.execute_workflow(
            self.standard_inputs("NO")
        )

        self.creation.assert_not_called()
        self.assertIn("Cancelled", output)

    def test_03_lowercase_yes_rejected(self):

        self.execute_workflow(
            self.standard_inputs("yes")
        )

        self.creation.assert_not_called()

    def test_04_empty_approval_rejected(self):

        self.execute_workflow(
            self.standard_inputs("")
        )

        self.creation.assert_not_called()

    def test_05_ambiguous_approval_rejected(self):

        self.execute_workflow(
            self.standard_inputs("YES please")
        )

        self.creation.assert_not_called()

    def test_06_empty_title_rejected(self):

        output = self.execute_workflow([
            "",
            START,
            END,
            DESCRIPTION,
        ])

        self.availability.assert_not_called()
        self.creation.assert_not_called()

        self.assertIn(
            "Event title is required",
            output,
        )

    def test_07_invalid_time_range_rejected(self):

        self.availability.side_effect = ValueError(
            "Invalid synthetic time interval"
        )

        output = self.execute_workflow([
            TITLE,
            END,
            START,
            DESCRIPTION,
        ])

        self.creation.assert_not_called()

        self.assertIn(
            "Calendar operation failed",
            output,
        )

    def test_08_busy_interval_rejected(self):

        self.availability.return_value = {
            **AVAILABLE,
            "available": False,
            "conflicts": [{"summary": "Synthetic conflict"}],
        }

        output = self.execute_workflow([
            TITLE,
            START,
            END,
            DESCRIPTION,
        ])

        self.creation.assert_not_called()

        self.assertIn(
            "requested time is busy",
            output,
        )

    def test_09_conflict_after_approval(self):

        self.creation.return_value = {
            "created": False,
            "message": "Requested time overlaps an event.",
        }

        output = self.execute_workflow(
            self.standard_inputs("YES")
        )

        self.creation.assert_called_once()

        self.assertIn("Event not created", output)

        self.assertNotIn(
            "SUCCESS: Calendar event created.",
            output,
        )

    def test_10_api_failure_does_not_report_success(self):

        self.creation.side_effect = RuntimeError(
            "Synthetic sensitive error detail"
        )

        output = self.execute_workflow(
            self.standard_inputs("YES")
        )

        self.assertIn(
            "Calendar operation failed",
            output,
        )

        self.assertNotIn(
            "SUCCESS: Calendar event created.",
            output,
        )

        self.assertNotIn(
            "Synthetic sensitive error detail",
            output,
        )

    def test_11_private_identifiers_are_hidden(self):

        output = self.execute_workflow(
            self.standard_inputs("YES")
        )

        self.assertNotIn(CONFIG["calendar_id"], output)
        self.assertNotIn(CREATED["id"], output)
        self.assertNotIn(CREATED["link"], output)

        self.assertIn(
            "Private event identifiers: HIDDEN",
            output,
        )

    def test_12_missing_configuration_blocks_creation(self):

        self.config.side_effect = FileNotFoundError(
            "Synthetic missing configuration"
        )

        output = self.execute_workflow([
            TITLE,
            START,
            END,
            DESCRIPTION,
        ])

        self.availability.assert_not_called()
        self.creation.assert_not_called()

        self.assertIn(
            "Calendar operation failed",
            output,
        )

    def test_13_approved_normalized_interval_used(self):

        self.execute_workflow([
            TITLE,
            "2030-01-15T04:30:00Z",
            "2030-01-15T05:30:00Z",
            DESCRIPTION,
            "YES",
        ])

        arguments = self.creation.call_args.kwargs

        self.assertEqual(arguments["start_time"], START)
        self.assertEqual(arguments["end_time"], END)

    def test_14_preview_displayed_before_approval(self):

        output = io.StringIO()

        def user_input(prompt):

            if "Event title" in prompt:
                return TITLE

            if prompt.startswith("Start"):
                return START

            if prompt.startswith("End"):
                return END

            if prompt.startswith("Description"):
                return DESCRIPTION

            if "Type YES" in prompt:

                preview = output.getvalue()

                self.assertIn(
                    CONFIG["calendar_name"],
                    preview,
                )

                self.assertIn(
                    CONFIG["timezone"],
                    preview,
                )

                self.assertIn(TITLE, preview)
                self.assertIn(START, preview)
                self.assertIn(END, preview)
                self.assertIn(DESCRIPTION, preview)

                self.creation.assert_not_called()

                return "NO"

            raise AssertionError("Unexpected input prompt.")

        with patch("builtins.input", side_effect=user_input):
            with redirect_stdout(output):
                workflow.run_approved_event_workflow()

        self.creation.assert_not_called()

    def test_15_interrupted_approval_blocks_creation(self):

        output = self.execute_workflow([
            TITLE,
            START,
            END,
            DESCRIPTION,
            KeyboardInterrupt(),
        ])

        self.creation.assert_not_called()
        self.assertIn("interrupted", output)


if __name__ == "__main__":

    print("=== HUMAN APPROVAL WORKFLOW TESTS ===")
    print("Test data: Synthetic")
    print("Calendar operations: Mocked")
    print("Live Google API requests: None")
    print()

    suite = unittest.defaultTestLoader.loadTestsFromTestCase(
        CalendarApprovalTests
    )

    result = unittest.TextTestRunner(
        stream=sys.stdout,
        verbosity=2,
    ).run(suite)

    failed = len(result.failures) + len(result.errors)

    print("\n=== APPROVAL TEST SUMMARY ===")
    print("Total tests:", result.testsRun)
    print("Passed:", result.testsRun - failed)
    print("Failed:", failed)
    print("Actual calendar events created: 0")
    print("Live Google API requests executed: NO")

    print(
        "Approval workflow verification:",
        "PASS" if result.wasSuccessful() else "FAIL",
    )

    raise SystemExit(
        0 if result.wasSuccessful() else 1
    )
