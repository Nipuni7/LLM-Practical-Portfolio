
"""Build a persistent vector index for the university RAG assistant."""

import time
from pathlib import Path

from langchain_chroma import Chroma
from langchain_ollama import OllamaEmbeddings

from config import (
    VECTOR_DB_DIR,
    DOCUMENT_DIR,
    OLLAMA_BASE_URL,
    EMBEDDING_MODEL,
    COLLECTION_NAME,
)
from ingest import load_pdf_documents, create_chunks


def build_vector_index(
    document_dir: Path = DOCUMENT_DIR,
    vector_db_dir: Path = VECTOR_DB_DIR,
) -> Chroma:
    """Generate embeddings and store document chunks in ChromaDB."""

    document_dir = Path(document_dir)
    vector_db_dir = Path(vector_db_dir)

    documents = load_pdf_documents(document_dir)
    chunks = create_chunks(documents)

    if not chunks:
        raise ValueError("No searchable chunks were generated.")

    embedding_model = OllamaEmbeddings(
        model=EMBEDDING_MODEL,
        base_url=OLLAMA_BASE_URL,
    )

    vector_store = Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function=embedding_model,
        persist_directory=str(vector_db_dir),
    )

    # Avoid accidentally mixing an existing index with a new dataset.
    existing_records = vector_store.get()["ids"]

    if existing_records:
        raise RuntimeError(
            "The vector collection already contains records. "
            "Verify the existing index before rebuilding."
        )

    chunk_ids = [
        chunk.metadata["chunk_id"]
        for chunk in chunks
    ]

    print("\n=== VECTOR INDEX CONSTRUCTION ===")
    print(f"Loaded page documents: {len(documents)}")
    print(f"Searchable chunks: {len(chunks)}")
    print(f"Embedding model: {EMBEDDING_MODEL}")
    print(f"Collection name: {COLLECTION_NAME}")
    print(f"Database directory: {vector_db_dir}")
    print("Generating and storing embeddings...", flush=True)

    start_time = time.perf_counter()

    vector_store.add_documents(
        documents=chunks,
        ids=chunk_ids,
    )

    elapsed_time = time.perf_counter() - start_time

    stored_records = vector_store.get()["ids"]

    assert len(stored_records) == len(chunks)
    assert set(stored_records) == set(chunk_ids)

    print("\n=== INDEX CONSTRUCTION RESULTS ===")
    print(f"Expected records: {len(chunks)}")
    print(f"Stored records: {len(stored_records)}")
    print(f"Unique record IDs: {len(set(stored_records))}")
    print(f"Index construction time: {elapsed_time:.2f} seconds")
    print(f"Database directory exists: {vector_db_dir.is_dir()}")
    print("\nPersistent vector index construction: PASS")

    return vector_store


if __name__ == "__main__":
    build_vector_index()
