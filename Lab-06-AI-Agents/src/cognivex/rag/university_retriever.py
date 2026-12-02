"""Retrieve university evidence using the existing Lab 05 RAG pipeline."""

import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[3]

LAB05_ROOT = PROJECT_ROOT.parent / "Lab-05-RAG-Pipeline"


def search_university_documents(
    question: str,
    k: int = 4,
    *,
    vector_db_dir: Path | None = None,
) -> str:
    """Retrieve relevant university document chunks with source metadata."""

    question = question.strip()

    if not question:
        raise ValueError("The university question cannot be empty.")

    if not LAB05_ROOT.is_dir():
        raise FileNotFoundError("The Lab 05 RAG project is missing.")

    lab05_path = str(LAB05_ROOT)

    if lab05_path not in sys.path:
        sys.path.insert(0, lab05_path)

    from config import TOP_K
    from knowledge_base import get_active_knowledge_base
    from rag_pipeline import (
        create_vector_store,
        retrieve_documents,
    )

    if not isinstance(k, int) or not 1 <= k <= TOP_K:
        raise ValueError(f"k must be between 1 and {TOP_K}.")

    if vector_db_dir is None:
        active = get_active_knowledge_base()
        vector_db_dir = active["vector_db_dir"]

    vector_db_dir = Path(vector_db_dir).resolve()

    if not (vector_db_dir / "chroma.sqlite3").is_file():
        raise FileNotFoundError("The university vector database is missing.")

    vector_store = create_vector_store(
        vector_db_dir=vector_db_dir
    )

    results = retrieve_documents(
        question,
        vector_store,
    )[:k]

    if not results:
        return "No relevant university document evidence was found."

    evidence = []

    for index, (document, distance) in enumerate(
        results, start=1
    ):
        metadata = document.metadata

        source = metadata["source"]
        page = metadata["page"]
        chunk_id = metadata["chunk_id"]

        if not isinstance(page, int) or page < 1:
            raise ValueError("Invalid document page metadata.")

        evidence.append(
            f"Result {index}\n"
            f"Source: {source}\n"
            f"Page: {page}\n"
            f"Chunk ID: {chunk_id}\n"
            f"Programme: {metadata.get('programme', 'General')}\n"
            f"Academic year: {metadata.get('academic_year', 0)}\n"
            f"Distance: {float(distance):.6f}\n"
            f"Content:\n{document.page_content}"
        )

    return "\n\n---\n\n".join(evidence)
