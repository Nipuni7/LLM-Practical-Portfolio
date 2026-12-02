"""Verify programme coverage protection and supported retrieval.

PUSL3205 - Lab 06 - Part D.
"""

import hashlib
import re
import sys

from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from cognivex.agents import rag_agent
from cognivex.agents.calendar_agent import run_calendar_agent
from cognivex.memory import sqlite_memory
from cognivex.rag.university_retriever import (
    search_university_documents,
)


def file_hash(path):

    if not path.exists():
        return None

    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():

    target = Path(sys.argv[1]).resolve()
    original = sqlite_memory.DATABASE_PATH.resolve()

    if target == original or not target.is_file():
        raise RuntimeError("Unsafe regression database path.")

    original_hash = file_hash(original)
    target_hash = file_hash(target)

    checks = []

    def record(label, condition):

        passed = bool(condition)
        checks.append(passed)

        print(label + ":", "PASS" if passed else "FAIL")

    print("=== PROGRAMME GROUNDING VERIFICATION ===")

    with (
        patch.object(
            sqlite_memory,
            "DATABASE_PATH",
            target,
        ),
        patch.object(
            rag_agent,
            "ChatOllama",
            side_effect=RuntimeError("Unexpected LLM call"),
        ) as model,
        patch.object(
            rag_agent,
            "search_university_knowledge",
        ) as retrieval,
    ):

        questions = [
            (
                "G01",
                "What modules are offered in Data Science?",
            ),
            (
                "G02",
                "What is the Data Science curriculum?",
            ),
        ]

        for label, question in questions:

            print(f"\n=== {label}: UNSUPPORTED CURRICULUM ===")
            print("User:", question)

            answer = run_calendar_agent(question)

            print("Assistant:", answer)

            record(
                "Safe abstention",
                "could not find sufficient information"
                in answer.casefold()
                and "verified module list"
                in answer.casefold(),
            )

        record(
            "Unsupported requests stopped before LLM and retrieval",
            model.call_count == 0
            and len(retrieval.mock_calls) == 0,
        )

    print("\n=== G03: DEGREE AVAILABILITY RETRIEVAL ===")

    evidence = search_university_documents(
        "Does NSBM offer a BSc in Data Science?"
    )

    print(evidence)

    record(
        "Data Science degree evidence retrieved",
        "data science" in evidence.casefold()
        and "Page: 7" in evidence
        and "NSBM_International_Course_Guidebook.pdf"
        in evidence,
    )

    print("\n=== G04: FILTERED ACADEMIC RETRIEVAL ===")

    evidence = search_university_documents(
        "What are the second year Software Engineering modules?"
    )

    print(evidence)

    programmes = re.findall(
        r"^Programme: ([^\n]+)",
        evidence,
        flags=re.MULTILINE,
    )

    years = re.findall(
        r"^Academic year: (\d+)",
        evidence,
        flags=re.MULTILINE,
    )

    record(
        "Correct programme metadata",
        bool(programmes)
        and all(
            value == "Software Engineering"
            for value in programmes
        ),
    )

    record(
        "Correct academic year metadata",
        bool(years)
        and all(value == "2" for value in years),
    )

    print("\n=== G05: GENERAL UNIVERSITY RETRIEVAL ===")

    evidence = search_university_documents(
        "What student clubs are available at NSBM?"
    )

    print(evidence)

    record(
        "Student club evidence retrieved",
        "Source:" in evidence
        and "Page:" in evidence
        and bool(
            re.search(
                r"rotaract|aiesec|athletics|volunteers club",
                evidence,
                flags=re.IGNORECASE,
            )
        ),
    )

    print("\n=== MEMORY PROTECTION ===")

    record(
        "Regression memory unchanged",
        file_hash(target) == target_hash,
    )

    record(
        "Original memory unchanged",
        file_hash(original) == original_hash,
    )

    print("\n=== FINAL VERIFICATION SUMMARY ===")

    print("Total checks:", len(checks))
    print("Passed:", sum(checks))
    print("Failed:", len(checks) - sum(checks))

    print(
        "Programme grounding verification:",
        "PASS" if all(checks) else "FAIL",
    )

    return 0 if all(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
