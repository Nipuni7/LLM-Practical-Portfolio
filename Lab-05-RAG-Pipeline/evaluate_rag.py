"""Evaluate the university RAG assistant using document-based questions."""

import json
import csv
from datetime import datetime
from pathlib import Path
from statistics import mean

from config import PROJECT_ROOT, LLM_MODEL, EMBEDDING_MODEL
from knowledge_base import get_active_knowledge_base
from rag_pipeline import (
    create_vector_store,
    create_language_model,
    answer_question,
)


def source_pairs(sources):
    """Return unique document and page references."""

    return {
        (source["source"], int(source["page"]))
        for source in sources
    }


def main():
    dataset_path = (
        PROJECT_ROOT
        / "data"
        / "evaluation"
        / "evaluation_questions.json"
    )

    questions = json.loads(
        dataset_path.read_text(encoding="utf-8")
    )

    active = get_active_knowledge_base()

    vector_store = create_vector_store(
        active["vector_db_dir"]
    )

    language_model = create_language_model()

    output_dir = PROJECT_ROOT / "results" / "evaluation"
    output_dir.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    json_path = output_dir / f"evaluation_{timestamp}.json"
    csv_path = output_dir / f"evaluation_{timestamp}.csv"

    results = []

    print("\n=== UNIGUIDE AI - FINAL RAG EVALUATION ===")
    print("Knowledge base:", active["version"])
    print("Language model:", LLM_MODEL)
    print("Embedding model:", EMBEDDING_MODEL)
    print("Total questions:", len(questions))

    for index, item in enumerate(questions, start=1):

        print("\n" + "=" * 70)
        print(f"[{index}/{len(questions)}] {item['question_id']}")
        print("Category:", item["category"])
        print("Question:", item["question"])

        try:
            response = answer_question(
                item["question"],
                vector_store,
                language_model,
            )

            expected = source_pairs(
                item["expected_sources"]
            )

            retrieved = source_pairs(
                response["retrieved_sources"]
            )

            cited = source_pairs(
                response["sources"]
            )

            retrieval_recall = (
                len(expected & retrieved) / len(expected)
                if expected else None
            )

            citation_recall = (
                len(expected & cited) / len(expected)
                if expected else None
            )

            abstention_correct = (
                response["abstained"]
                == (not item["answerable"])
            )

            record = {
                **item,
                "status": "completed",
                "actual_answer": response["answer"],
                "cited_sources": response["sources"],
                "retrieved_sources": response["retrieved_sources"],
                "metadata_filter": response["metadata_filter"],
                "abstained": response["abstained"],
                "abstention_correct": abstention_correct,
                "retrieval_recall": retrieval_recall,
                "citation_recall": citation_recall,
                "retrieval_time": response["retrieval_time"],
                "generation_time": response["generation_time"],
                "total_time": response["total_time"],
                "answer_correctness": None,
                "answer_completeness": None,
                "citation_faithfulness": None,
                "review_notes": "",
            }

            print("\nAnswer:")
            print(response["answer"])

            print("\nExpected answer:")
            for fact in item["expected_answer"]:
                print("-", fact)

            print("\nCited sources:")
            for source in response["sources"]:
                print(
                    source["source"],
                    "| Page", source["page"]
                )

            print("\nAbstention decision:",
                  "PASS" if abstention_correct else "FAIL")

            print("Retrieval recall:", retrieval_recall)
            print("Citation recall:", citation_recall)
            print(f"Total time: {response['total_time']:.2f}s")

        except Exception as error:

            record = {
                **item,
                "status": "error",
                "error": str(error),
            }

            print("Evaluation error:", error)

        results.append(record)

        # Preserve completed results after each question.
        payload = {
            "evaluation_timestamp": timestamp,
            "knowledge_base_version": active["version"],
            "language_model": LLM_MODEL,
            "embedding_model": EMBEDDING_MODEL,
            "results": results,
        }

        json_path.write_text(
            json.dumps(payload, indent=4, ensure_ascii=False),
            encoding="utf-8"
        )

    fields = [
        "question_id",
        "category",
        "question",
        "answerable",
        "status",
        "expected_answer",
        "actual_answer",
        "expected_sources",
        "cited_sources",
        "retrieved_sources",
        "abstained",
        "abstention_correct",
        "retrieval_recall",
        "citation_recall",
        "retrieval_time",
        "generation_time",
        "total_time",
        "answer_correctness",
        "answer_completeness",
        "citation_faithfulness",
        "review_notes",
        "error",
    ]

    with csv_path.open(
        "w", newline="", encoding="utf-8-sig"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fields,
            extrasaction="ignore",
        )

        writer.writeheader()

        for record in results:

            row = record.copy()

            for key, value in row.items():
                if isinstance(value, (list, dict)):
                    row[key] = json.dumps(
                        value, ensure_ascii=False
                    )

            writer.writerow(row)

    completed = [
        item for item in results
        if item["status"] == "completed"
    ]

    answerable = [
        item for item in completed
        if item["answerable"]
    ]

    unsupported = [
        item for item in completed
        if not item["answerable"]
    ]

    print("\n=== FINAL AUTOMATED EVALUATION SUMMARY ===")
    print("Total questions:", len(questions))
    print("Completed:", len(completed))
    print("Execution errors:", len(results) - len(completed))

    print(
        "Correct abstention decisions:",
        f"{sum(r['abstention_correct'] for r in completed)}"
        f"/{len(questions)}"
    )

    print(
        "Unsupported questions correctly refused:",
        f"{sum(r['abstained'] for r in unsupported)}"
        f"/{sum(not q['answerable'] for q in questions)}"
    )

    if answerable:
        print(
            "Mean retrieval recall:",
            f"{mean(r['retrieval_recall'] for r in answerable):.2%}"
        )

        print(
            "Mean citation recall:",
            f"{mean(r['citation_recall'] for r in answerable):.2%}"
        )

    if completed:
        print(
            "Mean response time:",
            f"{mean(r['total_time'] for r in completed):.2f}s"
        )

    print("\nJSON results:", json_path)
    print("CSV results:", csv_path)
    print("Manual answer quality assessment: PENDING")
    print("\nEVALUATION EXECUTION: COMPLETE")


if __name__ == "__main__":
    main()
