"""Verify the LangChain memory search tool."""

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


def check(test_id, description, condition):
    global passed

    assert condition, f"{test_id}: {description} failed"

    passed += 1
    print(f"{test_id}: {description} - PASS")


print("=== MEMORY SEARCH TOOL VERIFICATION ===")

original_directory = memory.DATABASE_DIRECTORY
original_path = memory.DATABASE_PATH

try:
    with tempfile.TemporaryDirectory() as directory:

        memory.DATABASE_DIRECTORY = Path(directory)
        memory.DATABASE_PATH = (
            Path(directory) / "test_memory_tool.db"
        )

        memory.initialize_database()

        check(
            "MST-01",
            "Correct registered tool name",
            search_conversation_memory.name
            == "search_conversation_memory",
        )

        schema = (
            search_conversation_memory
            .args_schema.model_json_schema()
        )

        check(
            "MST-02",
            "Required keyword argument",
            "keyword" in schema.get("required", []),
        )

        empty_result = search_conversation_memory.invoke(
            {"keyword": "Alex"}
        )

        check(
            "MST-03",
            "Empty database response",
            empty_result
            == "No matching conversation memories found.",
        )

        memory.save_interaction(
            "My name is Alex.",
            "Nice to meet you, Alex!",
        )

        memory.save_interaction(
            "My favourite subject is Data Science.",
            "Data Science is your favourite subject.",
        )

        result = search_conversation_memory.invoke(
            {"keyword": "name"}
        )

        print("\n=== RETRIEVED MEMORY EVIDENCE ===")
        print(result)
        print()

        check(
            "MST-04",
            "Retrieve correct remembered name",
            "My name is Alex." in result,
        )

        check(
            "MST-05",
            "Include original assistant response",
            "Nice to meet you, Alex!" in result,
        )

        check(
            "MST-06",
            "Include memory ID and timestamp",
            "Memory ID:" in result
            and "Timestamp:" in result,
        )

        check(
            "MST-07",
            "Exclude unrelated conversations",
            "Data Science" not in result,
        )

        subject_result = (
            search_conversation_memory.invoke(
                {"keyword": "Data Science"}
            )
        )

        check(
            "MST-08",
            "Retrieve another remembered fact",
            "My favourite subject is Data Science."
            in subject_result,
        )

        unknown_result = (
            search_conversation_memory.invoke(
                {"keyword": "UnknownPersonXYZ"}
            )
        )

        check(
            "MST-09",
            "Handle unknown information",
            unknown_result
            == "No matching conversation memories found.",
        )

        rejected = False

        try:
            search_conversation_memory.invoke(
                {"keyword": " "}
            )
        except ValueError:
            rejected = True

        check(
            "MST-10",
            "Reject blank search keyword",
            rejected,
        )

finally:
    memory.DATABASE_DIRECTORY = original_directory
    memory.DATABASE_PATH = original_path

print("\n=== MEMORY SEARCH TOOL SUMMARY ===")
print(f"Passed tests: {passed}/10")
print("Temporary database: Cleaned up")
print("Actual database: Not modified")

assert passed == 10

print("MEMORY SEARCH TOOL VERIFICATION: PASS")
