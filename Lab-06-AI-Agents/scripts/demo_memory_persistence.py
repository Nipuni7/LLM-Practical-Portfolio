"""Demonstrate persistent memory across Python processes."""

import sys
from pathlib import Path

project_root = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(project_root / "src"))

from cognivex.memory import sqlite_memory as memory
from cognivex.agents.memory_agent import run_agent

memory.DATABASE_DIRECTORY = (
    project_root / "data" / "memory" / "persistence_test"
)

memory.DATABASE_PATH = (
    memory.DATABASE_DIRECTORY / "persistence_test.db"
)

mode = sys.argv[1]

print(f"Execution mode: {mode}")
print("Model: llama3.2:3b")
print("Database: Dedicated persistence test database")

if mode == "store":

    if memory.DATABASE_PATH.exists():
        raise RuntimeError(
            "Test database already exists. "
            "Review before repeating the experiment."
        )

    memory.initialize_database()

    assert memory.get_recent_interactions() == []

    request = "My name is Nipuni."

    print(f"\nUser: {request}")

    answer = run_agent(request)

    print(f"\nCognivex AI: {answer}")

    records = memory.get_recent_interactions()

    assert any(
        item["user_message"] == request
        for item in records
    )

    print("\nConversation storage: PASS")
    print("First Python process completed.")

elif mode == "recall":

    assert memory.DATABASE_PATH.is_file()

    records = memory.get_recent_interactions()

    assert any(
        item["user_message"] == "My name is Nipuni."
        for item in records
    )

    print("Existing memory after restart: PASS")

    request = "What is my name?"

    print(f"\nUser: {request}")

    answer = run_agent(request)

    print(f"\nCognivex AI: {answer}")

    print("\nRecall response captured for manual assessment.")
    print("Second Python process completed.")

else:
    raise ValueError("Unsupported execution mode.")

