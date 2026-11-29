"""Manage versioned knowledge bases without replacing the active index."""

import json
import os
import re
import uuid
from datetime import datetime, timezone
from pathlib import Path

import chromadb

from config import (
    PROJECT_ROOT,
    DOCUMENT_DIR,
    VECTOR_DB_DIR,
    COLLECTION_NAME,
)


DATA_DIR = PROJECT_ROOT / "data"
VERSIONS_DIR = DATA_DIR / "knowledge_base_versions"
ACTIVE_POINTER = DATA_DIR / "active_index.json"


def get_active_knowledge_base() -> dict:
    """Resolve the currently active document and index directories."""

    if not ACTIVE_POINTER.exists():
        return {
            "version": "baseline",
            "document_dir": DOCUMENT_DIR,
            "vector_db_dir": VECTOR_DB_DIR,
        }

    pointer = json.loads(
        ACTIVE_POINTER.read_text(encoding="utf-8")
    )

    version = pointer["version"]

    if not re.fullmatch(r"kb_[a-f0-9]{32}", version):
        raise ValueError("Invalid knowledge base version identifier.")

    version_dir = VERSIONS_DIR / version

    document_dir = version_dir / "documents"
    vector_db_dir = version_dir / "vector_store"

    if not document_dir.is_dir() or not vector_db_dir.is_dir():
        raise RuntimeError(
            "The active knowledge base is incomplete."
        )

    return {
        "version": version,
        "document_dir": document_dir,
        "vector_db_dir": vector_db_dir,
    }


def create_candidate_version() -> dict:
    """Prepare independent directories for a new knowledge base."""

    version = f"kb_{uuid.uuid4().hex}"

    version_dir = VERSIONS_DIR / version

    document_dir = version_dir / "documents"
    vector_db_dir = version_dir / "vector_store"

    document_dir.mkdir(parents=True, exist_ok=False)
    vector_db_dir.mkdir(exist_ok=False)

    return {
        "version": version,
        "document_dir": document_dir,
        "vector_db_dir": vector_db_dir,
    }


def verify_index(
    vector_db_dir: Path,
    expected_chunks: list,
) -> dict:
    """Verify stored records against the expected document chunks."""

    if not vector_db_dir.is_dir():
        raise FileNotFoundError("Candidate index directory is missing.")

    client = chromadb.PersistentClient(
        path=str(vector_db_dir)
    )

    collection = client.get_collection(
        name=COLLECTION_NAME
    )

    records = collection.get(
        include=["documents", "metadatas"]
    )

    expected = {
        chunk.metadata["chunk_id"]: (
            chunk.page_content,
            chunk.metadata,
        )
        for chunk in expected_chunks
    }

    actual = {
        record_id: (content, metadata)
        for record_id, content, metadata in zip(
            records["ids"],
            records["documents"],
            records["metadatas"],
            strict=True,
        )
    }

    if not expected:
        raise ValueError("No expected chunks were supplied.")

    if len(expected) != len(expected_chunks):
        raise RuntimeError("Duplicate expected chunk identifiers.")

    if len(records["ids"]) != len(expected):
        raise RuntimeError("Candidate index record count mismatch.")

    if actual != expected:
        raise RuntimeError(
            "Candidate index content or metadata mismatch."
        )

    sources = sorted({
        metadata["source"]
        for metadata in records["metadatas"]
    })

    return {
        "record_count": len(records["ids"]),
        "sources": sources,
        "verified": True,
    }


def activate_version(
    version: str,
    expected_chunks: list,
) -> dict:
    """Activate a verified version using an atomic pointer update."""

    if not re.fullmatch(r"kb_[a-f0-9]{32}", version):
        raise ValueError("Invalid knowledge base version identifier.")

    version_dir = VERSIONS_DIR / version

    document_dir = version_dir / "documents"
    vector_db_dir = version_dir / "vector_store"

    if not document_dir.is_dir():
        raise FileNotFoundError("Candidate documents are missing.")

    verification = verify_index(
        vector_db_dir,
        expected_chunks,
    )

    pdf_names = sorted(
        path.name
        for path in document_dir.glob("*.pdf")
    )

    if pdf_names != verification["sources"]:
        raise RuntimeError(
            "Candidate documents and indexed sources do not match."
        )

    pointer = {
        "version": version,
        "activated_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "record_count": verification["record_count"],
        "sources": verification["sources"],
    }

    temporary_pointer = ACTIVE_POINTER.with_suffix(
        ".json.tmp"
    )

    try:
        with temporary_pointer.open(
            "w", encoding="utf-8"
        ) as file:

            json.dump(pointer, file, indent=4)
            file.flush()
            os.fsync(file.fileno())

        os.replace(
            temporary_pointer,
            ACTIVE_POINTER,
        )

    finally:
        if temporary_pointer.exists():
            temporary_pointer.unlink()

    return pointer
