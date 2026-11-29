from pathlib import Path
from datetime import datetime
import hashlib
import json
import csv
import time

from knowledge_base import get_active_knowledge_base
from rag_pipeline import (
    create_vector_store,
    create_language_model,
    answer_question,
)

ROOT = Path(__file__).resolve().parent
DATASET = ROOT / "data/evaluation/heldout_questions.json"
OUTPUT_DIR = ROOT / "results/evaluation"

EXPECTED_HASH = (
    "8df82cbd4503fa650c1a4594cf022d2f0"
    "ced22ac178c9d9876b87cf7828da0ad"
)


def source_pages(sources):
    return {
        (str(item["source"]), int(item["page"]))
        for item in sources
    }


def page_recall(expected, actual):
    if not expected:
        return None

    return len(expected.intersection(actual)) / len(expected)


def main():

    dataset_hash = hashlib.sha256(
        DATASET.read_bytes()
    ).hexdigest()

    assert dataset_hash == EXPECTED_HASH, (
        "Held-out dataset has changed."
    )

    questions = json.loads(
        DATASET.read_text(encoding="utf-8")
    )

    assert len(questions) == 8

    protected_files = [
        ROOT / "rag_pipeline.py",
        ROOT / "config.py",
        ROOT / "evaluate_rag.py",
        ROOT / "data/evaluation/evaluation_questions.json",
    ]

    original_hashes = {
        file: hashlib.sha256(file.read_bytes()).hexdigest()
        for file in protected_files
    }

    active = get_active_knowledge_base()

    document_names = {
        file.name
        for file in Path(active["document_dir"]).glob("*.pdf")
    }

    assert document_names == {
        "NSBM_Computing_Awards_Handbook.pdf",
        "NSBM_International_Course_Guidebook.pdf",
    }, "Unexpected active documents."

    print("\n=== HELD-OUT EVALUATION ===")
    print("Dataset SHA-256:", dataset_hash)
    print("Knowledge base:", active["version"])
    print("Questions:", len(questions))

    vector_store = create_vector_store(
        Path(active["vector_db_dir"])
    )

    language_model = create_language_model()

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    json_path = OUTPUT_DIR / f"heldout_{timestamp}.json"
    csv_path = OUTPUT_DIR / f"heldout_{timestamp}.csv"

    records = []
    started = time.perf_counter()

    for item in questions:

        print("\n" + "=" * 65)
        print(item["question_id"], item["question"])
        print("=" * 65)

        record = dict(item)

        try:
            result = answer_question(
                item["question"],
                vector_store,
                language_model,
            )

            expected = source_pages(
                item["expected_sources"]
            )

            retrieved = source_pages(
                result["retrieved_sources"]
            )

            cited = source_pages(
                result["sources"]
            )

            record.update({
                "answer": result["answer"],
                "abstained": result["abstained"],
                "abstention_correct": (
                    result["abstained"]
                    == (not item["answerable"])
                ),
                "retrieval_page_recall": page_recall(
                    expected, retrieved
                ),
                "citation_page_recall": page_recall(
                    expected, cited
                ),
                "retrieved_sources": result["retrieved_sources"],
                "cited_sources": result["sources"],
                "metadata_filter": result["metadata_filter"],
                "retrieval_time": result["retrieval_time"],
                "generation_time": result["generation_time"],
                "total_time": result["total_time"],
                "manual_correct_fields": None,
                "manual_supplied_fields": None,
                "manual_review_notes": None,
                "error": None,
            })

            print("Expected:", item["expected_answer"])
            print("Generated:", result["answer"])
            print("Abstained:", result["abstained"])
            print(
                "Abstention decision correct:",
                record["abstention_correct"]
            )

            print(
                "Retrieval page recall:",
                record["retrieval_page_recall"]
            )

            print(
                "Citation page recall:",
                record["citation_page_recall"]
            )

            print(
                "Total response time:",
                round(result["total_time"], 2),
                "seconds"
            )

            for source in result["sources"]:
                print(
                    "Cited source:",
                    source["source"],
                    "| Page:",
                    source["page"]
                )

        except Exception as error:
            record["error"] = str(error)
            print("ERROR:", error)

        records.append(record)

        json_path.write_text(
            json.dumps(
                records,
                indent=4,
                ensure_ascii=False,
                default=str
            ),
            encoding="utf-8"
        )

    columns = [
        "question_id",
        "category",
        "question",
        "answerable",
        "expected_answer",
        "answer",
        "abstained",
        "abstention_correct",
        "retrieval_page_recall",
        "citation_page_recall",
        "retrieval_time",
        "generation_time",
        "total_time",
        "manual_correct_fields",
        "manual_supplied_fields",
        "manual_review_notes",
        "error",
    ]

    with csv_path.open(
        "w", newline="", encoding="utf-8-sig"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=columns,
            extrasaction="ignore"
        )

        writer.writeheader()
        writer.writerows(records)

    successful = [
        record for record in records
        if record["error"] is None
    ]

    answerable = [
        record for record in successful
        if record["answerable"]
    ]

    unsupported = [
        record for record in successful
        if not record["answerable"]
    ]

    def mean_metric(items, key):
        values = [
            item[key] for item in items
            if item.get(key) is not None
        ]

        return (
            sum(values) / len(values)
            if values else None
        )

    def percentage(value):
        return (
            f"{value * 100:.2f}%"
            if value is not None else "N/A"
        )

    print("\n=== HELD-OUT EVALUATION SUMMARY ===")

    print("Total questions:", len(records))
    print("Successful executions:", len(successful))
    print("Execution errors:", len(records) - len(successful))

    print(
        "Abstention decision accuracy:",
        percentage(
            mean_metric(successful, "abstention_correct")
        )
    )

    print(
        "Answerable question response rate:",
        percentage(
            mean_metric(answerable, "abstention_correct")
        )
    )

    print(
        "Unsupported question rejection rate:",
        percentage(
            mean_metric(unsupported, "abstention_correct")
        )
    )

    print(
        "Retrieval page recall:",
        percentage(
            mean_metric(answerable, "retrieval_page_recall")
        )
    )

    print(
        "Citation page recall:",
        percentage(
            mean_metric(answerable, "citation_page_recall")
        )
    )

    latency = mean_metric(successful, "total_time")

    print(
        "Mean response time:",
        f"{latency:.2f} seconds"
        if latency is not None else "N/A"
    )

    print(
        "Evaluation runtime:",
        round(time.perf_counter() - started, 2),
        "seconds"
    )

    for file, expected_hash in original_hashes.items():
        actual_hash = hashlib.sha256(
            file.read_bytes()
        ).hexdigest()

        assert actual_hash == expected_hash, (
            f"Unexpected modification: {file.name}"
        )

    assert hashlib.sha256(
        DATASET.read_bytes()
    ).hexdigest() == dataset_hash

    assert get_active_knowledge_base()["version"] == active["version"]

    print("Production pipeline unchanged: PASS")
    print("Original evaluation dataset unchanged: PASS")
    print("Held-out dataset unchanged: PASS")
    print("Active knowledge-base version unchanged: PASS")
    print("JSON:", json_path.name)
    print("CSV:", csv_path.name)
    print("Manual factual assessment: PENDING")

    if len(successful) == len(questions):
        print("\nHELD-OUT EVALUATION EXECUTION: PASS")
    else:
        print("\nHELD-OUT EVALUATION: EXECUTION ERRORS DETECTED")


if __name__ == "__main__":
    main()
