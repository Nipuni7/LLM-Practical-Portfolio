"""Evaluate Calculator and SQLite memory integration."""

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

print("=== CALCULATOR AND MEMORY INTEGRATION ===")
print("Model: llama3.2:3b")
print("Database: Isolated test database")

try:
    with tempfile.TemporaryDirectory() as directory:

        memory.DATABASE_DIRECTORY = Path(directory)
        memory.DATABASE_PATH = (
            Path(directory) / "calculator_memory_test.db"
        )

        memory.initialize_database()

        assert memory.get_recent_interactions() == []

        print("Initial database state: Empty")

        test_cases = [
            (
                "B-CAL-01",
                "Calculator execution",
                "Calculate 25 multiplied by 4.",
            ),
            (
                "B-CAL-02",
                "Recall previous calculation",
                "What calculation did I ask you to perform earlier?",
            ),
            (
                "B-CAL-03",
                "Unknown memory handling",
                "What is my favourite colour?",
            ),
        ]

        for test_id, description, request in test_cases:

            print(f"\n=== {test_id}: {description} ===")
            print(f"User: {request}")

            answer = run_agent(request)

            print(f"\nCognivex AI: {answer}")
            print("Response captured for manual assessment.")

        print("\n=== STORED CONVERSATION EVIDENCE ===")

        records = memory.get_recent_interactions()

        for record in records:
            print(f"\nMemory ID: {record['id']}")
            print(f"User: {record['user_message']}")
            print(f"Assistant: {record['assistant_response']}")

        print(f"\nStored interactions: {len(records)}")

finally:
    memory.DATABASE_DIRECTORY = original_directory
    memory.DATABASE_PATH = original_path

print("\n=== INTEGRATION TEST SUMMARY ===")
print("Test cases executed: 3")
print("Temporary database: Cleaned up")
print("Original database: Not modified")
print("Response assessment: Pending manual verification")
print("Integration test execution: COMPLETE")
