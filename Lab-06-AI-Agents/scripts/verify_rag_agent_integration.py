"""Verify university question answering using the Cognivex RAG agent."""

import json
import sys
import tempfile
import time

from pathlib import Path
from unittest.mock import patch

LAB_ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(LAB_ROOT / "src"))

from cognivex.agents import rag_agent
from cognivex.memory import sqlite_memory
from cognivex.rag.university_retriever import (
    search_university_documents,
)

report = json.loads(
    (
        LAB_ROOT / "results" /
        "rag_database_copy_verification.json"
    ).read_text(encoding="utf-8-sig")
)

assert report["verification"] == "PASS"

test_name = report["test_copy_name"]

assert test_name.startswith("rag_verified_")
assert Path(test_name).name == test_name

database = LAB_ROOT / "data" / "generated" / test_name

assert (database / "chroma.sqlite3").is_file()


def isolated_retrieval(question, k=4):
    return search_university_documents(
        question,
        k=k,
        vector_db_dir=database,
    )


tests = [
    {
        "id": "C-RAG-01",
        "question": (
            "What modules are offered in Year 2 "
            "of Software Engineering?"
        ),
        "citation": (
            "(Source: NSBM_Computing_Awards_Handbook.pdf, Page: 10)"
        ),
        "expected_modules": [
            "Operating Systems",
            "Introduction to Software Engineering",
            "Statistics for Computing",
            "Systems Analysis and Design",
            "Algorithms and Complexity",
            "Computer Networks",
            "Development of Enterprise Applications I",
            "Software Architecture",
            "Human Computer Interaction",
            "Business Processes and ERP",
        ],
    },
    {
        "id": "C-RAG-02",
        "question": "Name five student clubs available at NSBM.",
        "citation": (
            "(Source: NSBM_International_Course_Guidebook.pdf, Page: 15)"
        ),
        "expected_modules": [],
    },
]

print("=== COGNIVEX AI - RAG INTEGRATION RETEST ===")
print("Model: llama3.2:3b")
print("Database: Verified test copy")
print("Memory: Isolated temporary SQLite database")

passed = 0

with tempfile.TemporaryDirectory(
    prefix="cognivex_rag_retest_"
) as temp:

    memory_directory = Path(temp)

    with patch.multiple(
        sqlite_memory,
        DATABASE_DIRECTORY=memory_directory,
        DATABASE_PATH=memory_directory / "test_memory.db",
    ), patch(
        "cognivex.tools.rag_search_tool.search_university_documents",
        side_effect=isolated_retrieval,
    ) as retrieval:

        sqlite_memory.initialize_database()

        for test in tests:

            print(f"\n=== {test['id']} ===")
            print("User:", test["question"])

            previous_calls = retrieval.call_count
            start = time.perf_counter()

            answer = rag_agent.run_agent(test["question"])

            elapsed = time.perf_counter() - start

            print("\n=== FINAL AGENT ANSWER ===")
            print(answer)
            print(f"Response time: {elapsed:.3f} seconds")

            checks = {
                "RAG tool executed": (
                    retrieval.call_count > previous_calls
                ),
                "Expected citation present": (
                    test["citation"] in answer
                ),
                "Memory storage protected": (
                    len(sqlite_memory.get_recent_interactions()) == 0
                ),
            }

            modules = test["expected_modules"]

            if modules:
                matched = [
                    module for module in modules
                    if module.casefold() in answer.casefold()
                ]

                print(
                    f"Expected modules matched: "
                    f"{len(matched)}/{len(modules)}"
                )

                checks["All expected module names present"] = (
                    len(matched) == len(modules)
                )

            else:
                print("Club names require manual factual assessment.")

            for label, result in checks.items():
                print(f"{label}: {'PASS' if result else 'FAIL'}")

            if all(checks.values()):
                passed += 1
                print("Automated checks: PASS")
            else:
                print("Automated checks: FAIL")

        print("\n=== MEMORY VERIFICATION ===")
        print(
            "Stored interactions:",
            len(sqlite_memory.get_recent_interactions())
        )

print("Temporary memory cleanup: PASS")

print("\n=== FINAL SUMMARY ===")
print(f"Automated checks passed: {passed}/{len(tests)}")
print("Manual factual assessment: REQUIRED")

if passed != len(tests):
    print("STEP 22.8.7: RETEST REQUIRED")
    sys.exit(1)

print("STEP 22.8.7: AUTOMATED INTEGRATION CHECKS PASSED")
