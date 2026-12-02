"""Functional tests for SQLite conversation memory."""

import sys
import tempfile
from pathlib import Path

sys.path.insert(
    0,
    str(Path(__file__).resolve().parents[1] / "src")
)

from cognivex.memory import sqlite_memory as memory

passed = 0


def check(test_id, description, condition):
    global passed

    assert condition, f"{test_id}: {description} failed"

    passed += 1
    print(f"{test_id}: {description} - PASS")


def rejects_value_error(function, *args):
    try:
        function(*args)
    except ValueError:
        return True

    return False


print("=== SQLITE MEMORY FUNCTIONAL TESTS ===")

original_directory = memory.DATABASE_DIRECTORY
original_path = memory.DATABASE_PATH

try:
    with tempfile.TemporaryDirectory() as directory:

        memory.DATABASE_DIRECTORY = Path(directory)
        memory.DATABASE_PATH = (
            Path(directory) / "test_memory.db"
        )

        memory.initialize_database()

        check(
            "MEM-01",
            "Temporary database initialization",
            memory.DATABASE_PATH.is_file(),
        )

        check(
            "MEM-02",
            "Initially empty memory",
            memory.get_recent_interactions() == [],
        )

        first_id = memory.save_interaction(
            "My name is Alex.",
            "Nice to meet you, Alex!",
        )

        check(
            "MEM-03",
            "Save conversation",
            isinstance(first_id, int) and first_id > 0,
        )

        recent = memory.get_recent_interactions()

        check(
            "MEM-04",
            "Retrieve saved conversation",
            len(recent) == 1
            and recent[0]["user_message"] == "My name is Alex."
            and recent[0]["assistant_response"]
            == "Nice to meet you, Alex!",
        )

        results = memory.search_interactions("Alex")

        check(
            "MEM-05",
            "Search remembered information",
            len(results) == 1
            and results[0]["id"] == first_id,
        )

        check(
            "MEM-06",
            "Case-insensitive ASCII keyword search",
            len(memory.search_interactions("alex")) == 1,
        )

        check(
            "MEM-07",
            "Unknown memory search",
            memory.search_interactions("UnknownPersonXYZ") == [],
        )

        check(
            "MEM-08",
            "Reject empty user message",
            rejects_value_error(
                memory.save_interaction, "", "Response"
            ),
        )

        check(
            "MEM-09",
            "Reject empty assistant response",
            rejects_value_error(
                memory.save_interaction, "Question", ""
            ),
        )

        check(
            "MEM-10",
            "Reject empty search keyword",
            rejects_value_error(
                memory.search_interactions, " "
            ),
        )

        check(
            "MEM-11",
            "Reject invalid retrieval limit",
            rejects_value_error(
                memory.get_recent_interactions, 0
            ),
        )

        check(
            "MEM-12",
            "Reject invalid search limit",
            rejects_value_error(
                memory.search_interactions, "Alex", 101
            ),
        )

        check(
            "MEM-13",
            "Treat SQL wildcard as literal text",
            memory.search_interactions("%") == [],
        )

        check(
            "MEM-14",
            "Parameterized SQL search",
            memory.search_interactions(
                "' OR 1=1 --"
            ) == [],
        )

        second_id = memory.save_interaction(
            "My favourite subject is Data Science.",
            "Data Science is your favourite subject.",
        )

        recent = memory.get_recent_interactions()

        check(
            "MEM-15",
            "Most recent interaction ordering",
            len(recent) == 2
            and recent[0]["id"] == second_id,
        )

        check(
            "MEM-16",
            "Retrieval limit enforcement",
            len(memory.get_recent_interactions(1)) == 1,
        )

finally:
    memory.DATABASE_DIRECTORY = original_directory
    memory.DATABASE_PATH = original_path

print("\n=== FUNCTIONAL TEST SUMMARY ===")
print(f"Passed tests: {passed}/16")
print("Temporary test database: Cleaned up")
print("Production database: Not modified")

assert passed == 16

print("SQLITE MEMORY FUNCTIONAL TESTS: PASS")
