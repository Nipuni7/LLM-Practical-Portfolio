"""Generate reproducible visualisations from RAG evaluation results."""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent
EVALUATION_DIR = ROOT / "results" / "evaluation"
FIGURE_DIR = ROOT / "results" / "figures"

FIGURE_DIR.mkdir(parents=True, exist_ok=True)

# Load the original evaluation and experimental results.
baseline = json.loads(
    (EVALUATION_DIR / "evaluation_20261129_222536.json")
    .read_text(encoding="utf-8")
)

structured = json.loads(
    (EVALUATION_DIR / "structured_output_trial_20261129_223339.json")
    .read_text(encoding="utf-8")
)

manual = pd.read_csv(
    EVALUATION_DIR / "manual_assessment.csv"
)


def get_records(data):
    """Extract question-level evaluation records."""
    if isinstance(data, list):
        return data

    for key in ("results", "records", "evaluations"):
        if isinstance(data.get(key), list):
            return data[key]

    raise ValueError("Evaluation records not found.")


def get_recall(record, kind):
    """Calculate expected source-page recall."""
    expected = {
        (source["source"], int(source["page"]))
        for source in record["expected_sources"]
    }

    actual = {
        (source["source"], int(source["page"]))
        for source in record.get(kind, [])
    }

    return len(expected & actual) / len(expected)


def calculate_metrics(records):
    """Calculate metrics from question-level results."""
    answerable = [r for r in records if r["answerable"]]
    unsupported = [r for r in records if not r["answerable"]]

    assert len(records) == 20
    assert len(answerable) == 16
    assert len(unsupported) == 4
    assert all("abstained" in r for r in records)

    return {
        "retrieval_recall": np.mean([
            get_recall(r, "retrieved_sources")
            for r in answerable
        ]) * 100,

        "citation_recall": np.mean([
            get_recall(r, "cited_sources")
            if "cited_sources" in r
            else get_recall(r, "sources")
            for r in answerable
        ]) * 100,

        "decision_accuracy": np.mean([
            r["abstained"] == (not r["answerable"])
            for r in records
        ]) * 100,

        "answer_rate": np.mean([
            not r["abstained"]
            for r in answerable
        ]) * 100,

        "unsupported_rejection": np.mean([
            r["abstained"]
            for r in unsupported
        ]) * 100,
    }


baseline_metrics = calculate_metrics(get_records(baseline))
structured_metrics = calculate_metrics(get_records(structured))

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 10,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "figure.facecolor": "white",
})


def save_bar_chart(labels, values, title, subtitle, filename):
    """Create a labelled percentage-based horizontal chart."""
    fig, ax = plt.subplots(figsize=(10, 5.5))

    bars = ax.barh(labels, values, color="#356A96", height=0.55)

    ax.bar_label(
        bars,
        labels=[f"{value:.2f}%" for value in values],
        padding=5,
    )

    ax.set_xlim(0, 115)
    ax.set_xticks(np.arange(0, 101, 20))
    ax.set_xlabel("Percentage (%)")
    ax.invert_yaxis()
    ax.grid(axis="x", alpha=0.18)
    ax.set_axisbelow(True)

    fig.suptitle(title, fontsize=16, fontweight="bold")
    ax.set_title(subtitle, fontsize=10, color="#555555", pad=15)

    fig.tight_layout(rect=[0, 0, 1, 0.93])

    path = FIGURE_DIR / filename
    fig.savefig(path, dpi=300, bbox_inches="tight")
    plt.close(fig)

    print("Created:", path.name)


# Figure 1: Original RAG pipeline performance.
save_bar_chart(
    [
        "Retrieval page recall",
        "Citation page recall",
        "Abstention decision accuracy",
        "Unsupported question rejection",
    ],
    [
        baseline_metrics["retrieval_recall"],
        baseline_metrics["citation_recall"],
        baseline_metrics["decision_accuracy"],
        baseline_metrics["unsupported_rejection"],
    ],
    "Original RAG Pipeline Performance",
    "Development benchmark: 20 questions (16 answerable, 4 unsupported)",
    "01_rag_pipeline_performance.png",
)


# Figure 2: Manual factual answer assessment.
save_bar_chart(
    [
        "Mean correctness",
        "Mean completeness",
        "Correct fact coverage",
        "Fully correct requested facts",
    ],
    [
        manual["correctness"].mean() * 100,
        manual["completeness"].mean() * 100,
        manual["correct_fact_coverage"].mean() * 100,
        (
            manual["correct_fields"] == manual["expected_fields"]
        ).mean() * 100,
    ],
    "Manual Answer Quality Assessment",
    "Original pipeline: 16 answerable questions",
    "02_manual_answer_quality.png",
)


# Figure 3: Original and structured RAG comparison.
labels = [
    "Abstention decision accuracy",
    "Answerable question response rate",
    "Citation page recall",
    "Unsupported question rejection",
]

keys = [
    "decision_accuracy",
    "answer_rate",
    "citation_recall",
    "unsupported_rejection",
]

original_values = [baseline_metrics[key] for key in keys]
structured_values = [structured_metrics[key] for key in keys]

positions = np.arange(len(labels))
height = 0.32

fig, ax = plt.subplots(figsize=(11, 6))

original_bars = ax.barh(
    positions - height / 2,
    original_values,
    height,
    label="Original RAG",
    color="#356A96",
)

structured_bars = ax.barh(
    positions + height / 2,
    structured_values,
    height,
    label="Structured RAG",
    color="#9CA3AF",
)

for bars, values in [
    (original_bars, original_values),
    (structured_bars, structured_values),
]:
    ax.bar_label(
        bars,
        labels=[f"{value:.2f}%" for value in values],
        padding=4,
        fontsize=9,
    )

ax.set_yticks(positions, labels)
ax.invert_yaxis()
ax.set_xlim(0, 115)
ax.set_xticks(np.arange(0, 101, 20))
ax.set_xlabel("Percentage (%)")
ax.grid(axis="x", alpha=0.18)
ax.set_axisbelow(True)
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.13), ncol=2)

fig.suptitle(
    "Original vs Structured RAG",
    fontsize=16,
    fontweight="bold",
)

ax.set_title(
    "Comparison using the same 20-question development benchmark",
    fontsize=10,
    color="#555555",
    pad=15,
)

fig.tight_layout(rect=[0, 0, 1, 0.93])

path = FIGURE_DIR / "03_rag_approach_comparison.png"

fig.savefig(path, dpi=300, bbox_inches="tight")
plt.close(fig)

print("Created:", path.name)


# Display calculated metrics for verification.
print("\n=== ORIGINAL RAG METRICS ===")

for name, value in baseline_metrics.items():
    print(f"{name}: {value:.2f}%")

print("\n=== STRUCTURED RAG METRICS ===")

for name, value in structured_metrics.items():
    print(f"{name}: {value:.2f}%")

print("\nVISUALISATION GENERATION: COMPLETE")
