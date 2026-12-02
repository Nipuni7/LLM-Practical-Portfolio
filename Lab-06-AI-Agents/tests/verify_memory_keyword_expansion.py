"""Verify controlled keyword expansion in SQLite memory search."""

import re
import sys
import tempfile
from pathlib import Path

sys.path.insert(
    0,
    str(Path(__file__).resolve().parents[1] / "src")
)

from cognivex.memory import sqlite_memory as memory
from cognivex.tools.memory_search_tool import (
    search_conversation_memory,
)


passed = 0


def verify(condition, description):
    global passed

    if not condition:
        raise AssertionError(description)

    passed += 1
    print(f"{description}: PASS")


def search(keyword):
    return search_conversation_memory.invoke(
        {"keyword": keyword}
    )


def memory_ids(response):
    return [
        int(value)
        for value in re.findall(
            r"^Memory ID: (\d+)$",
            response,
            flags=re.MULTILINE,
        )
    ]


original_directory = memory.DATABASE_DIRECTORY
original_path = memory.DATABASE_PATH

print("=== MEMORY KEYWORD EXPANSION REGRESSION ===")
print("Database: Isolated test database")
print("Test data: Synthetic conversation records")

try:
    with tempfile.TemporaryDirectory() as directory:

        memory.DATABASE_DIRECTORY = Path(directory)
        memory.DATABASE_PATH = (
            Path(directory) / "keyword_regression.db"
        )

        memory.initialize_database()

        calculation_id = memory.save_interaction(
            user_message="Calculate 25 multiplied by 4.",
            assistant_response="25 * 4 = 100",
        )

        memory.save_interaction(
            user_message="My name is Nipuni.",
            assistant_response="Hello Nipuni!",
        )

        unrelated_id = memory.save_interaction(
            user_message="Tell me about university libraries.",
            assistant_response="Libraries provide study resources.",
        )

        print("\n=== KEYWORD VARIANT TESTS ===")

        for index, keyword in enumerate(
            [
                "calculation",
                "calculate",
                "calculated",
                "calculations",
                "CALCULATION",
            ],
            start=1,
        ):

            result = search(keyword)

            verify(
                calculation_id in memory_ids(result),
                f"B-KW-{index:02d}: {keyword} matching",
            )

        print("\n=== RETRIEVAL QUALITY TESTS ===")

        duplicate_id = memory.save_interaction(
            user_message="Calculate another expression.",
            assistant_response="Calculation completed.",
        )

        result = search("calculation")
        ids = memory_ids(result)

        verify(
            ids.count(duplicate_id) == 1
            and len(ids) == len(set(ids)),
            "B-KW-06: Duplicate record prevention",
        )

        verify(
            unrelated_id not in ids,
            "B-KW-07: Unrelated record exclusion",
        )

        verify(
            "My name is Nipuni." in search("name"),
            "B-KW-08: Existing name recall",
        )

        verify(
            search("favourite colour")
            == "No matching conversation memories found.",
            "B-KW-09: Unknown keyword handling",
        )

        print("\n=== RECORD LIMIT AND ORDERING ===")

        for number in range(1, 8):
            memory.save_interaction(
                user_message=f"Calculate {number} plus 1.",
                assistant_response=str(number + 1),
            )

        result = search("calculation")
        ids = memory_ids(result)

        verify(
            len(ids) == 5,
            "B-KW-10: Maximum five records",
        )

        verify(
            ids == sorted(ids, reverse=True),
            "B-KW-11: Recent-first ordering",
        )

        print("\n=== INPUT VALIDATION ===")

        blank_rejected = False

        try:
            search("   ")
        except ValueError:
            blank_rejected = True

        verify(
            blank_rejected,
            "B-KW-12: Blank keyword rejection",
        )

finally:
    memory.DATABASE_DIRECTORY = original_directory
    memory.DATABASE_PATH = original_path

print("\n=== REGRESSION TEST SUMMARY ===")
print(f"Tests passed: {passed}/12")
print("Temporary database: Cleaned up")
print("Original database: Not modified")

assert passed == 12

print("Keyword expansion regression: PASS")
