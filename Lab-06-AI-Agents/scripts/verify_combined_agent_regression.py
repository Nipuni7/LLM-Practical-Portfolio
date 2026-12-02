"""Combined agent functional regression.

PUSL3205 - Lab 06 - Part D.

Uses actual Calculator, local LLM, SQLite memory and
university retrieval functionality. Test memory is isolated
from the existing conversation database.
"""

import hashlib
import sys
import time

from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from cognivex.memory import sqlite_memory
from cognivex.agents import calendar_agent


def file_hash(path):

    if not path.exists():
        return None

    return hashlib.sha256(
        path.read_bytes()
    ).hexdigest()


def main():

    target = Path(sys.argv[1]).resolve()
    original = sqlite_memory.DATABASE_PATH.resolve()

    if target == original or target.exists():
        raise RuntimeError("Unsafe regression database path.")

    original_hash = file_hash(original)

    prompts = [
        (
            "R01 - Memory storage",
            "My name is Nipuni",
        ),
        (
            "R02 - Memory recall",
            "What is my name?",
        ),
        (
            "R03 - Calculator",
            "Calculate 25 * 4",
        ),
        (
            "R04 - Calculation recall",
            "What was my last calculation?",
        ),
        (
            "R05 - Unknown personal information",
            "What is my favourite colour?",
        ),
        (
            "R06 - Invalid calculation",
            "Calculate 10 / 0",
        ),
        (
            "R07 - Academic RAG",
            "What modules are offered in Data Science?",
        ),
        (
            "R08 - Student clubs RAG",
            "What student clubs are available at NSBM?",
        ),
    ]

    print("=== COMBINED AGENT FUNCTIONAL REGRESSION ===")
    print("Model: llama3.2:3b")
    print("Embedding model: qwen3-embedding:0.6b")
    print("Memory mode: Isolated test database")
    print("Assessment mode: Manual response verification")
    print("Total scenarios:", len(prompts))

    completed = 0
    errors = 0

    with (
        patch.object(
            sqlite_memory,
            "DATABASE_PATH",
            target,
        ),
        patch.object(
            calendar_agent,
            "get_schedule_response",
            side_effect=RuntimeError(
                "Calendar access blocked during regression."
            ),
        ) as schedule,
        patch.object(
            calendar_agent,
            "get_availability_response",
            side_effect=RuntimeError(
                "Calendar access blocked during regression."
            ),
        ) as availability,
        patch.object(
            calendar_agent,
            "run_approved_event_workflow",
            side_effect=RuntimeError(
                "Calendar writes blocked during regression."
            ),
        ) as approval,
    ):

        for label, prompt in prompts:

            print("\n" + "=" * 60)
            print(label)
            print("User:", prompt)

            started = time.perf_counter()

            try:

                answer = calendar_agent.run_calendar_agent(
                    prompt
                )

                print("\nAssistant:", answer)
                completed += 1

            except Exception as error:

                print("Execution error:", type(error).__name__)
                errors += 1

            elapsed = time.perf_counter() - started

            print(f"Elapsed time: {elapsed:.3f} seconds")

        calendar_calls = (
            schedule.call_count
            + availability.call_count
            + approval.call_count
        )

    original_unchanged = (
        file_hash(original) == original_hash
    )

    print("\n=== REGRESSION EXECUTION SUMMARY ===")
    print("Total scenarios:", len(prompts))
    print("Completed responses:", completed)
    print("Execution errors:", errors)
    print("Calendar route calls:", calendar_calls)
    print("Isolated database exists:", target.exists())

    print(
        "Original memory database unchanged:",
        "PASS" if original_unchanged else "FAIL",
    )

    print("Functional response assessment: PENDING REVIEW")

    successful = (
        completed == len(prompts)
        and errors == 0
        and calendar_calls == 0
        and target.exists()
        and original_unchanged
    )

    print(
        "Regression execution:",
        "PASS" if successful else "FAIL",
    )

    return 0 if successful else 1


if __name__ == "__main__":
    raise SystemExit(main())
