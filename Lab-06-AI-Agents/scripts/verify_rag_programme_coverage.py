"""Inspect the existing university knowledge base coverage.

PUSL3205 - Lab 06.

Reads indexed documents and metadata without requesting
document insertion, deletion or index rebuilding.
"""

import re
import sys

from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LAB05_ROOT = ROOT.parent / "Lab-05-RAG-Pipeline"

sys.path.insert(0, str(LAB05_ROOT))

from knowledge_base import get_active_knowledge_base
from rag_pipeline import (
    create_vector_store,
    identify_question_context,
    build_metadata_filter,
)


def main():

    print("=== UNIVERSITY KNOWLEDGE BASE COVERAGE AUDIT ===")

    active = get_active_knowledge_base()

    vector_store = create_vector_store(
        vector_db_dir=active["vector_db_dir"]
    )

    records = vector_store.get(
        include=["documents", "metadatas"]
    )

    documents = records["documents"]
    metadatas = records["metadatas"]

    if len(documents) != len(metadatas):
        raise RuntimeError("Document and metadata counts differ.")

    print("\n=== 1. INDEXED DOCUMENT INVENTORY ===")

    print("Total indexed chunks:", len(documents))

    source_counts = Counter(
        metadata.get("source", "Unknown")
        for metadata in metadatas
    )

    for source, count in sorted(source_counts.items()):
        print(f"{source}: {count} chunks")

    print("\n=== 2. PROGRAMME METADATA COVERAGE ===")

    programme_counts = Counter(
        metadata.get("programme", "Unknown")
        for metadata in metadatas
    )

    for programme, count in sorted(programme_counts.items()):
        print(f"{programme}: {count} chunks")

    print("\n=== 3. DATA SCIENCE TEXT COVERAGE ===")

    matches = []

    for document, metadata in zip(documents, metadatas):

        occurrences = list(
            re.finditer(
                r"\bdata[\s-]+science\b",
                document,
                flags=re.IGNORECASE,
            )
        )

        if not occurrences:
            continue

        matches.append(metadata)

        print("\nSource:", metadata.get("source"))
        print("Page:", metadata.get("page"))
        print("Programme:", metadata.get("programme"))
        print("Academic year:", metadata.get("academic_year"))
        print("Chunk ID:", metadata.get("chunk_id"))

        for match in occurrences[:3]:

            start = max(0, match.start() - 180)
            end = min(len(document), match.end() + 180)

            excerpt = " ".join(
                document[start:end].split()
            )

            print("Evidence excerpt:", excerpt)

    print("\nChunks mentioning Data Science:", len(matches))

    print("\n=== 4. QUERY FILTER DIAGNOSIS ===")

    questions = [
        "What modules are offered in Data Science?",
        "What are the second year Software Engineering modules?",
        "What modules are offered in Computer Science?",
        "What student clubs are available at NSBM?",
    ]

    for question in questions:

        print("\nQuestion:", question)

        print(
            "Identified context:",
            identify_question_context(question),
        )

        print(
            "Metadata filter:",
            build_metadata_filter(question),
        )

    print("\n=== AUDIT SUMMARY ===")

    print(
        "Data Science metadata chunks:",
        programme_counts.get("Data Science", 0),
    )

    print("Data Science text matches:", len(matches))
    print("Explicit index write requests: 0")
    print("Index rebuilding requested: NO")
    print("LLM generation requests: 0")
    print("Coverage audit: COMPLETE")


if __name__ == "__main__":
    main()
