"""Verify memory storage protection using actual LLM requests."""

import sys
import tempfile
from pathlib import Path

sys.path.insert(
    0,
    str(Path(__file__).resolve().parents[1] / "src")
)

from cognivex.memory import sqlite_memory as memory
from cognivex.agents.memory_agent import run_agent


original_directory = memory.DATABASE_DIRECTORY
original_path = memory.DATABASE_PATH

passed = 0
results = []

print("=== MEMORY STORAGE PROTECTION REGRESSION ===")
print("Model: llama3.2:3b")
print("Database: Isolated test database")

try:
    with tempfile.TemporaryDirectory() as directory:

        memory.DATABASE_DIRECTORY = Path(directory)
        memory.DATABASE_PATH = (
            Path(directory) / "storage_regression.db"
        )

        memory.initialize_database()

        assert memory.get_recent_interactions() == []

        print("Initial database state: Empty")

        test_cases = [
            (
                "B-ST-01",
                "My name is Nipuni.",
                1,
            ),
            (
                "B-ST-02",
                "What is my name?",
                1,
            ),
            (
                "B-ST-03",
                "What is my favourite colour?",
                1,
            ),
            (
                "B-ST-04",
                "My favourite colour is blue.",
                2,
            ),
            (
                "B-ST-05",
                "What is my favourite colour?",
                2,
            ),
        ]

        for test_id, request, expected_count in test_cases:

            print(f"\n=== {test_id} ===")
            print(f"User: {request}")

            answer = run_agent(request)

            print(f"\nCognivex AI: {answer}")

            records = memory.get_recent_interactions(
                limit=100
            )

            actual_count = len(records)

            print(f"Expected records: {expected_count}")
            print(f"Actual records: {actual_count}")

            success = actual_count == expected_count

            if success:
                passed += 1

            status = "PASS" if success else "FAIL"

            print(f"Storage verification: {status}")

            results.append((test_id, status))

        print("\n=== FINAL STORED MEMORY EVIDENCE ===")

        records = memory.get_recent_interactions(
            limit=100
        )

        for record in records:
            print(f"\nMemory ID: {record['id']}")
            print(f"User: {record['user_message']}")
            print(f"Assistant: {record['assistant_response']}")

        expected_messages = {
            "My name is Nipuni.",
            "My favourite colour is blue.",
        }

        actual_messages = {
            record["user_message"]
            for record in records
        }

        content_verified = (
            actual_messages == expected_messages
            and len(records) == 2
        )

        print("\n=== FINAL DATABASE CONTENT CHECK ===")

        print(
            "Only original information retained:",
            "PASS" if content_verified else "FAIL",
        )

finally:
    memory.DATABASE_DIRECTORY = original_directory
    memory.DATABASE_PATH = original_path

print("\n=== REGRESSION TEST SUMMARY ===")

for test_id, status in results:
    print(f"{test_id}: {status}")

print(f"Storage tests passed: {passed}/5")
print("Temporary database: Cleaned up")
print("Original database: Not modified")
print("LLM answer quality: Pending manual assessment")

assert passed == 5, "Storage count verification failed."

assert content_verified, "Unexpected memory records found."

print("Memory storage protection regression: PASS")
