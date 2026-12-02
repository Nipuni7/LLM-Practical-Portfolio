"""Verify tool failure handling and memory protection."""

import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(
    0,
    str(Path(__file__).resolve().parents[1] / "src")
)

from langchain_core.messages import AIMessage

from cognivex.memory import sqlite_memory as memory
from cognivex.agents import memory_agent as agent


def verify(condition, description):
    if not condition:
        raise AssertionError(description)

    print(f"{description}: PASS")


original_directory = memory.DATABASE_DIRECTORY
original_path = memory.DATABASE_PATH

passed = 0

print("=== TOOL FAILURE REGRESSION TESTS ===")

try:
    with tempfile.TemporaryDirectory() as directory:

        memory.DATABASE_DIRECTORY = Path(directory)
        memory.DATABASE_PATH = (
            Path(directory) / "failure_regression.db"
        )

        memory.initialize_database()

        verify(
            memory.get_recent_interactions() == [],
            "Initial database empty",
        )

        cases = [
            (
                "B-ERR-01",
                "Error: Multiple Calculator windows are open.",
            ),
            (
                "B-ERR-02",
                "Error: Division by zero is not allowed.",
            ),
            (
                "B-ERR-03",
                "Tool execution failed: Simulated failure",
            ),
        ]

        for test_id, error_message in cases:

            print(f"\n=== {test_id}: Simulated tool failure ===")

            tool_request = AIMessage(
                content="",
                tool_calls=[
                    {
                        "name": "calculate_expression",
                        "args": {"expression": "25*4"},
                        "id": test_id,
                        "type": "tool_call",
                    }
                ],
            )

            with patch.object(agent, "ChatOllama") as model:

                bound_model = (
                    model.return_value.bind_tools.return_value
                )

                bound_model.invoke.return_value = tool_request

                with patch.object(
                    agent,
                    "calculate_expression",
                    SimpleNamespace(
                        name="calculate_expression",
                        invoke=lambda args: error_message,
                    ),
                ):

                    answer = agent.run_agent(
                        "Calculate 25 multiplied by 4."
                    )

                print(f"Agent response: {answer}")

                verify(
                    error_message in answer,
                    "Actual tool error returned",
                )

                verify(
                    bound_model.invoke.call_count == 1,
                    "Unsupported LLM synthesis prevented",
                )

                verify(
                    memory.get_recent_interactions() == [],
                    "Failed interaction not stored",
                )

            passed += 1

        print("\n=== B-ERR-04: Actual invalid calculation ===")

        request = "Calculate 25 divided by 0."

        print(f"User: {request}")

        answer = agent.run_agent(request)

        print(f"\nCognivex AI: {answer}")

        print(
            "Stored interactions:",
            len(memory.get_recent_interactions()),
        )

        print(
            "Actual model response requires manual assessment."
        )

finally:
    memory.DATABASE_DIRECTORY = original_directory
    memory.DATABASE_PATH = original_path

print("\n=== REGRESSION TEST SUMMARY ===")
print(f"Simulated failure tests passed: {passed}/3")
print("Actual invalid calculation: Executed")
print("Temporary database: Cleaned up")
print("Original database: Not modified")
print("Regression execution: COMPLETE")
