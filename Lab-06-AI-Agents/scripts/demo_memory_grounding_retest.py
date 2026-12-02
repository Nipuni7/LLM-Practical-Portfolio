"""Evaluate memory recall after grounding improvements."""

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

print("=== CORRECTED MEMORY AGENT RETEST ===")
print("Model: llama3.2:3b")
print("Database: Isolated test database")

try:
    with tempfile.TemporaryDirectory() as directory:

        memory.DATABASE_DIRECTORY = Path(directory)
        memory.DATABASE_PATH = (
            Path(directory) / "memory_retest.db"
        )

        memory.initialize_database()

        assert memory.get_recent_interactions() == []

        print("Initial database state: Empty")

        print("\n=== TEST 01: STORE USER INFORMATION ===")

        first_request = "My name is Nipuni."

        print(f"User: {first_request}")

        first_answer = run_agent(first_request)

        print(f"\nCognivex AI: {first_answer}")

        records = memory.get_recent_interactions()

        assert any(
            item["user_message"] == first_request
            for item in records
        ), "User information was not saved."

        print("Conversation storage: PASS")

        print("\n=== TEST 02: RECALL USER INFORMATION ===")

        second_request = "What is my name?"

        print(f"User: {second_request}")

        second_answer = run_agent(second_request)

        print(f"\nCognivex AI: {second_answer}")

        print("\n=== STORED MEMORY EVIDENCE ===")

        for record in memory.get_recent_interactions():
            print(f"Memory ID: {record['id']}")
            print(f"User: {record['user_message']}")
            print(f"Assistant: {record['assistant_response']}")
            print()

        print("Recall response captured for manual assessment.")

finally:
    memory.DATABASE_DIRECTORY = original_directory
    memory.DATABASE_PATH = original_path

print("\n=== RETEST EXECUTION SUMMARY ===")
print("Temporary database: Cleaned up")
print("Original database: Not modified")
print("Retest execution: COMPLETE")
