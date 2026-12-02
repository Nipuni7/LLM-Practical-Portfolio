from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from cognivex.agents import rag_agent
from cognivex.memory import sqlite_memory


def main():
    print("=== PART C: CALCULATOR AND MEMORY REGRESSION ===")
    print("Model: llama3.2:3b")
    print("Memory: isolated temporary SQLite database")

    with TemporaryDirectory(prefix="cognivex_rag_regression_") as temp:
        directory = Path(temp)
        database = directory / "regression.db"

        with patch.multiple(
            sqlite_memory,
            DATABASE_DIRECTORY=directory,
            DATABASE_PATH=database,
        ):
            sqlite_memory.initialize_database()

            cases = [
                ("C-REG-01", "My name is Nipuni."),
                ("C-REG-02", "What is my name?"),
                ("C-REG-03", "Calculate 25 multiplied by 4."),
                (
                    "C-REG-04",
                    "What calculation did I ask you to perform earlier?",
                ),
                ("C-REG-05", "What is my favourite colour?"),
                ("C-REG-06", "Calculate 25 divided by 0."),
            ]

            for case_id, question in cases:
                print("\n" + "=" * 65)
                print(f"Test: {case_id}")
                print(f"Question: {question}")

                before = len(
                    sqlite_memory.get_recent_interactions(limit=100)
                )

                answer = rag_agent.run_agent(question)

                after = len(
                    sqlite_memory.get_recent_interactions(limit=100)
                )

                print(f"\nFinal answer: {answer}")
                print(f"Memory records before: {before}")
                print(f"Memory records after: {after}")

            print("\n=== FINAL MEMORY INVENTORY ===")

            records = sqlite_memory.get_recent_interactions(limit=100)

            for record in reversed(records):
                print(f"Memory ID: {record['id']}")
                print(f"User: {record['user_message']}")

            print(f"Total stored interactions: {len(records)}")

    print("\nTemporary database cleanup: PASS")
    print("Original conversation database: not used by test")
    print("Execution complete. Review actual answers and tool results.")


if __name__ == "__main__":
    main()
