"""Validate and manage PDF documents for UniGuide AI."""

import hashlib
import re
from pathlib import Path

import pymupdf

from config import DOCUMENT_DIR


MAX_FILE_SIZE_MB = 25
MAX_FILE_SIZE_BYTES = MAX_FILE_SIZE_MB * 1024 * 1024


def calculate_hash(content: bytes) -> str:
    """Generate a SHA-256 fingerprint."""

    return hashlib.sha256(content).hexdigest()


def list_documents() -> list[dict]:
    """Return an inventory of available PDF documents."""

    DOCUMENT_DIR.mkdir(parents=True, exist_ok=True)

    documents = []

    for path in sorted(DOCUMENT_DIR.iterdir()):

        if not path.is_file() or path.suffix.lower() != ".pdf":
            continue

        content = path.read_bytes()

        documents.append({
            "filename": path.name,
            "size_bytes": len(content),
            "size_mb": round(len(content) / (1024 * 1024), 2),
            "sha256": calculate_hash(content),
        })

    return documents


def validate_filename(filename: str) -> str:
    """Check whether a PDF filename is safe."""

    if not filename or filename != Path(filename).name:
        raise ValueError("Invalid document filename.")

    if not re.fullmatch(
        r"[A-Za-z0-9][A-Za-z0-9 _.-]{0,119}\.[Pp][Dd][Ff]",
        filename,
    ):
        raise ValueError("Invalid PDF filename.")

    reserved_names = {
        "CON", "PRN", "AUX", "NUL",
        *(f"COM{i}" for i in range(1, 10)),
        *(f"LPT{i}" for i in range(1, 10)),
    }

    if filename.split(".")[0].strip().upper() in reserved_names:
        raise ValueError("This filename is reserved by Windows.")

    return filename[:-4] + ".pdf"


def validate_pdf(filename: str, content: bytes) -> dict:
    """Validate an uploaded PDF before indexing."""

    filename = validate_filename(filename)

    if not content:
        raise ValueError("The uploaded file is empty.")

    if len(content) > MAX_FILE_SIZE_BYTES:
        raise ValueError(
            f"PDF files must not exceed {MAX_FILE_SIZE_MB} MB."
        )

    try:
        with pymupdf.open(stream=content, filetype="pdf") as pdf:

            if not pdf.is_pdf:
                raise ValueError("The uploaded file is not a PDF.")

            if pdf.needs_pass:
                raise ValueError(
                    "Password-protected PDFs are not supported."
                )

            page_count = len(pdf)

            searchable_pages = sum(
                bool(page.get_text().strip())
                for page in pdf
            )

    except (pymupdf.FileDataError, RuntimeError) as error:
        raise ValueError(
            "The PDF could not be opened or processed."
        ) from error

    if page_count == 0:
        raise ValueError("The PDF contains no pages.")

    if searchable_pages == 0:
        raise ValueError(
            "No searchable text was found. "
            "Scanned PDFs require OCR before uploading."
        )

    return {
        "filename": filename,
        "size_bytes": len(content),
        "page_count": page_count,
        "searchable_pages": searchable_pages,
        "sha256": calculate_hash(content),
    }


def check_document_conflict(document: dict) -> None:
    """Prevent duplicate documents and accidental replacement."""

    for existing in list_documents():

        if existing["sha256"] == document["sha256"]:
            raise ValueError(
                f"Duplicate document: {existing['filename']}"
            )

        if (
            existing["filename"].casefold()
            == document["filename"].casefold()
        ):
            raise ValueError(
                "A document with this filename already exists. "
                "Rename the uploaded file before continuing."
            )


# Knowledge base update operations.
from contextlib import contextmanager
import msvcrt
import shutil

import knowledge_base as kb

from build_index import build_vector_index
from ingest import load_pdf_documents, create_chunks


@contextmanager
def knowledge_base_lock():
    """Prevent simultaneous knowledge base updates."""

    lock_path = kb.DATA_DIR / "knowledge_base.lock"
    lock_path.parent.mkdir(parents=True, exist_ok=True)

    with lock_path.open("a+b") as lock_file:

        if lock_path.stat().st_size == 0:
            lock_file.write(b"0")
            lock_file.flush()

        lock_file.seek(0)

        try:
            msvcrt.locking(
                lock_file.fileno(),
                msvcrt.LK_NBLCK,
                1,
            )

        except OSError as error:
            raise RuntimeError(
                "Another knowledge base update is in progress. "
                "Please try again shortly."
            ) from error

        try:
            yield

        finally:
            lock_file.seek(0)

            msvcrt.locking(
                lock_file.fileno(),
                msvcrt.LK_UNLCK,
                1,
            )


def list_active_documents() -> list[dict]:
    """Return documents belonging to the active knowledge base."""

    active = kb.get_active_knowledge_base()

    documents = []

    for path in sorted(
        active["document_dir"].glob("*.pdf")
    ):

        content = path.read_bytes()

        documents.append({
            "filename": path.name,
            "size_bytes": len(content),
            "size_mb": round(len(content) / (1024 * 1024), 2),
            "sha256": calculate_hash(content),
        })

    return documents


def update_knowledge_base(
    uploads=None,
    remove_names=None,
) -> dict:
    """Build and activate an updated document collection safely."""

    uploads = list(uploads or [])
    remove_names = list(remove_names or [])

    protected_names = {
        "nsbm_computing_awards_handbook.pdf",
        "nsbm_international_course_guidebook.pdf",
    }

    with knowledge_base_lock():

        active = kb.get_active_knowledge_base()

        existing = {
            path.name.casefold(): path
            for path in active["document_dir"].glob("*.pdf")
        }

        # Validate requested removals.
        removals = set()

        for filename in remove_names:

            filename = validate_filename(filename)
            key = filename.casefold()

            if key in protected_names:
                raise ValueError(
                    "The original university documents are protected."
                )

            if key not in existing:
                raise ValueError(
                    f"Document not found: {filename}"
                )

            removals.add(key)

        retained = {
            key: path
            for key, path in existing.items()
            if key not in removals
        }

        known_names = set(retained)

        known_hashes = {
            calculate_hash(path.read_bytes())
            for path in retained.values()
        }

        validated_uploads = []

        # Validate the complete upload batch before writing files.
        for filename, content in uploads:

            metadata = validate_pdf(filename, content)

            filename = metadata["filename"]
            key = filename.casefold()
            digest = metadata["sha256"]

            if key in protected_names:
                raise ValueError(
                    "Original university filenames are reserved."
                )

            if key in known_names:
                raise ValueError(
                    f"Filename already exists: {filename}"
                )

            if digest in known_hashes:
                raise ValueError(
                    f"Duplicate PDF content: {filename}"
                )

            known_names.add(key)
            known_hashes.add(digest)

            validated_uploads.append(
                (filename, content)
            )

        if not retained and not validated_uploads:
            raise ValueError(
                "The knowledge base must contain at least one PDF."
            )

        # Prepare an independent document collection.
        candidate = kb.create_candidate_version()

        for path in retained.values():

            destination = (
                candidate["document_dir"] / path.name
            )

            shutil.copy2(path, destination)

            if calculate_hash(path.read_bytes()) != calculate_hash(
                destination.read_bytes()
            ):
                raise RuntimeError(
                    f"Document copy verification failed: {path.name}"
                )

        for filename, content in validated_uploads:

            destination = (
                candidate["document_dir"] / filename
            )

            destination.write_bytes(content)

            if calculate_hash(destination.read_bytes()) != calculate_hash(
                content
            ):
                raise RuntimeError(
                    f"Upload verification failed: {filename}"
                )

        # Generate the new index without changing the active version.
        documents = load_pdf_documents(
            candidate["document_dir"]
        )

        chunks = create_chunks(documents)

        build_vector_index(
            document_dir=candidate["document_dir"],
            vector_db_dir=candidate["vector_db_dir"],
        )

        # Activate only after successful index verification.
        result = kb.activate_version(
            candidate["version"],
            chunks,
        )

        return {
            "previous_version": active["version"],
            "active_version": result["version"],
            "document_count": len(result["sources"]),
            "record_count": result["record_count"],
            "added_documents": [
                filename
                for filename, _ in validated_uploads
            ],
            "removed_documents": [
                existing[key].name
                for key in sorted(removals)
            ],
            "sources": result["sources"],
        }
