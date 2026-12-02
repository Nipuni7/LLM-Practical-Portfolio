"""Verify calculation recall through the combined agent.

Uses actual isolated SQLite memory and blocks unnecessary
Calculator, LLM and university retrieval calls.
"""

import hashlib
import sqlite3
import sys

from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from cognivex.memory import sqlite_memory
from cognivex.agents import rag_agent
from cognivex.agents.calendar_agent import run_calendar_agent


def file_hash(path):

    if not path.exists():
        return None

    return hashlib.sha256(path.read_bytes()).hexdigest()


def record_count(path):

    with closing(sqlite3.connect(path)) as connection:
        return connection.execute(
            "SELECT COUNT(*) FROM conversation_memory"
        ).fetchone()[0]


def main():

    target = Path(sys.argv[1]).resolve()
    original = sqlite_memory.DATABASE_PATH.resolve()

    if target == original or not target.is_file():
        raise RuntimeError("Unsafe regression database path.")

    original_hash = file_hash(original)
    count_before = record_count(target)

    checks = []

    def record(label, condition):

        passed = bool(condition)
        checks.append(passed)

        print(label + ":", "PASS" if passed else "FAIL")

    print("=== CALCULATION RECALL VERIFICATION ===")
    print("Memory mode: Existing isolated regression database")

    with (
        patch.object(
            sqlite_memory,
            "DATABASE_PATH",
            target,
        ),
        patch.object(
            rag_agent,
            "ChatOllama",
            side_effect=RuntimeError("LLM call blocked"),
        ) as model,
        patch.object(
            rag_agent,
            "open_calculator",
        ) as calculator,
        patch.object(
            rag_agent,
            "calculate_expression",
        ) as calculation,
        patch.object(
            rag_agent,
            "search_university_knowledge",
        ) as retrieval,
    ):

        prompts = [
            "What was my last calculation?",
            "Recall my previous calculation",
            "What did I calculate previously?",
        ]

        for index, prompt in enumerate(prompts, start=1):

            print(f"\n=== TEST {index}: RECALL ===")
            print("User:", prompt)

            answer = run_calendar_agent(prompt)

            print("Assistant:", answer)

            normalized = answer.casefold().replace(" ", "")

            record(
                "Previous calculation retrieved",
                "25*4" in normalized
                and "recorded calculation" in answer.casefold(),
            )

        print("\n=== TEST 4: EMPTY MEMORY ===")

        with TemporaryDirectory() as directory:

            empty_db = Path(directory) / "empty_memory.db"

            with patch.object(
                sqlite_memory,
                "DATABASE_PATH",
                empty_db,
            ):

                answer = run_calendar_agent(
                    "What was my last calculation?"
                )

                print("Assistant:", answer)

                record(
                    "Unknown calculation handled safely",
                    "could not find" in answer.casefold(),
                )

        print("\n=== TEST 5: UNNECESSARY TOOL CALLS ===")

        blocked_calls = (
            model.call_count
            + calculator.mock_calls.__len__()
            + calculation.mock_calls.__len__()
            + retrieval.mock_calls.__len__()
        )

        print("Unnecessary calls:", blocked_calls)

        record(
            "No LLM, Calculator or RAG calls",
            blocked_calls == 0,
        )

    print("\n=== TEST 6: MEMORY STORAGE PROTECTION ===")

    count_after = record_count(target)

    print("Records before:", count_before)
    print("Records after:", count_after)

    record(
        "Recall requests not stored again",
        count_before == count_after,
    )

    print("\n=== TEST 7: ORIGINAL DATABASE PROTECTION ===")

    record(
        "Original memory database unchanged",
        file_hash(original) == original_hash,
    )

    print("\n=== FINAL VERIFICATION SUMMARY ===")
    print("Total checks:", len(checks))
    print("Passed:", sum(checks))
    print("Failed:", len(checks) - sum(checks))

    print(
        "Calculation recall verification:",
        "PASS" if all(checks) else "FAIL",
    )

    return 0 if all(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
