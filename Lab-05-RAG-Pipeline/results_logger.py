"""Store and export local RAG question-answering results."""

import re
from datetime import datetime
from pathlib import Path
from threading import Lock

from config import PROJECT_ROOT

LOG_DIR = PROJECT_ROOT / "results" / "logs"

_write_lock = Lock()


def get_log_path(session_id: str) -> Path:
    """Return the results file for a valid session."""

    if not re.fullmatch(r"[a-f0-9]{32}", session_id):
        raise ValueError("Invalid session identifier.")

    return LOG_DIR / session_id / "Results.txt"


def format_result(result: dict, version: str) -> str:
    """Format a RAG response as a readable text record."""

    timestamp = datetime.now().astimezone().isoformat(
        timespec="seconds"
    )

    lines = [
        "=" * 72,
        "UNIGUIDE AI - QUESTION ANSWERING RESULT",
        "=" * 72,
        f"Date and time: {timestamp}",
        f"Knowledge base version: {version}",
        "",
        "QUESTION",
        result["question"],
        "",
        "ANSWER",
        result["answer"],
        "",
        "SOURCE REFERENCES",
    ]

    if result["sources"]:
        for source in result["sources"]:
            lines.append(
                f"[{source['source_id']}] "
                f"{source['source']} | "
                f"Page {source['page']} | "
                f"{source['chunk_id']}"
            )
    else:
        lines.append("No source references.")

    lines.extend([
        "",
        "RESPONSE PERFORMANCE",
        f"Retrieval time: {result['retrieval_time']:.2f} seconds",
        f"Generation time: {result['generation_time']:.2f} seconds",
        f"Total response time: {result['total_time']:.2f} seconds",
        f"Retrieved chunks: {len(result['retrieved_sources'])}",
        f"Abstained: {result['abstained']}",
        "=" * 72,
        "",
        "",
    ])

    return "\n".join(lines)


def save_result(
    result: dict,
    version: str,
    session_id: str,
) -> Path:
    """Append a completed response to the session log."""

    path = get_log_path(session_id)
    record = format_result(result, version)

    with _write_lock:
        path.parent.mkdir(parents=True, exist_ok=True)

        with path.open("a", encoding="utf-8") as file:
            file.write(record)

    return path


def read_results(session_id: str) -> str:
    """Read the current session's saved results."""

    path = get_log_path(session_id)

    with _write_lock:
        if not path.exists():
            return ""

        return path.read_text(encoding="utf-8")


def clear_results(session_id: str) -> None:
    """Delete the current session's results file."""

    path = get_log_path(session_id)

    with _write_lock:
        path.unlink(missing_ok=True)
