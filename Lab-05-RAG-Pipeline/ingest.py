
"""Load, clean and split university PDF documents for RAG."""

import re
import unicodedata
from pathlib import Path

import pymupdf
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

from config import DOCUMENT_DIR, CHUNK_SIZE, CHUNK_OVERLAP


HANDBOOK_NAME = "NSBM_Computing_Awards_Handbook.pdf"
GUIDEBOOK_NAME = "NSBM_International_Course_Guidebook.pdf"


# Programme boundaries identified from the supplied handbook.
HANDBOOK_PROGRAMMES = (
    (6, 8, "Management Information Systems"),
    (9, 11, "Software Engineering"),
    (12, 14, "Computer Science"),
    (15, 17, "Computer Networks"),
    (18, 19, "Multimedia"),
)


def clean_text(text: str) -> str:
    """Remove repeated handbook footers and excess whitespace."""

    cleaned_lines = []

    for line in text.splitlines():
        line = line.strip()

        if "COMPUTING AWARDS HANDBOOK" in line.upper():
            continue

        line = re.sub(r"[ \t]+", " ", line)
        cleaned_lines.append(line)

    text = "\n".join(cleaned_lines)
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()


def normalise_guidebook_text(text: str) -> str:
    """Normalise typographic characters in the guidebook."""

    return unicodedata.normalize("NFKC", text)


def extract_club_page(page) -> str:
    """Preserve club categories using verified page coordinates."""

    regions = (
        (0, 0, 595.28, 165),
        (0, 165, 180, 340),
        (180, 165, 390, 340),
        (390, 165, 595.28, 260),
        (390, 260, 595.28, 340),
        (0, 340, 595.28, 375),
        (0, 375, 235, 805),
        (235, 375, 415, 805),
        (415, 375, 595.28, 805),
    )

    sections = []

    for coordinates in regions:
        region = pymupdf.Rect(coordinates)

        text = page.get_text(
            "text",
            clip=region,
            sort=True,
        ).strip()

        if text:
            sections.append(text)

    return "\n\n".join(sections)


def extract_guidebook_page(page, page_number: int) -> str:
    """Extract guidebook text while preserving related blocks."""

    if page_number == 15:
        return normalise_guidebook_text(
            extract_club_page(page)
        )

    blocks = []

    for block in page.get_text("blocks", sort=False):

        if block[6] != 0:
            continue

        text = block[4].strip()

        if not text:
            continue

        # Remove the repeated guidebook footer.
        if (
            block[1] >= page.rect.height * 0.95
            and "COURSE GUIDEBOOK" in text.upper()
        ):
            continue

        blocks.append(block)

    if not blocks:
        return ""

    # These pages contain verified two-column layouts.
    if page_number in (7, 11, 12):

        midpoint = page.rect.width / 2

        headings = []
        left_column = []
        right_column = []

        for block in blocks:

            x0, y0, x1, y1 = block[:4]

            if x0 < midpoint < x1:
                headings.append(block)

            elif x0 < midpoint:
                left_column.append(block)

            else:
                right_column.append(block)

        headings.sort(key=lambda block: block[1])
        left_column.sort(key=lambda block: block[1])
        right_column.sort(key=lambda block: block[1])

        ordered_blocks = (
            headings + left_column + right_column
        )

    else:
        # Preserve complete text blocks on other pages.
        ordered_blocks = blocks

    text = "\n\n".join(
        block[4].strip()
        for block in ordered_blocks
    )

    return normalise_guidebook_text(text)


def extract_page_text(
    page,
    source: str,
    page_number: int,
) -> str:
    """Select the extraction method for each document."""

    if source == GUIDEBOOK_NAME:

        text = extract_guidebook_page(
            page,
            page_number,
        )

    else:
        text = page.get_text(sort=True)

    return clean_text(text)


def identify_programme(source: str, page: int) -> str:
    """Identify the programme using verified handbook page ranges."""

    if source == HANDBOOK_NAME:

        for start, end, programme in HANDBOOK_PROGRAMMES:

            if start <= page <= end:
                return programme

    return "General"


def load_pdf_documents(
    document_dir: Path = DOCUMENT_DIR,
) -> list[Document]:
    """Load PDF pages with source and programme metadata."""

    document_dir = Path(document_dir)

    pdf_files = sorted(document_dir.glob("*.pdf"))

    if not pdf_files:
        raise FileNotFoundError(
            f"No PDF documents found in {document_dir}"
        )

    documents = []

    for pdf_path in pdf_files:

        with pymupdf.open(pdf_path) as pdf:

            for page_number, page in enumerate(pdf, start=1):

                text = extract_page_text(
                    page,
                    pdf_path.name,
                    page_number,
                )

                if not text:
                    continue

                documents.append(
                    Document(
                        page_content=text,
                        metadata={
                            "source": pdf_path.name,
                            "page": page_number,
                            "programme": identify_programme(
                                pdf_path.name,
                                page_number,
                            ),
                        },
                    )
                )

    return documents


def split_academic_sections(
    document: Document,
) -> list[Document]:
    """Separate academic-year sections without mixing years."""

    pattern = r"(?im)^\s*YEAR[ \t]+(\d{1,2})[ \t]*$"
    matches = list(re.finditer(pattern, document.page_content))

    if not matches:
        return [
            Document(
                page_content=document.page_content,
                metadata={
                    **document.metadata,
                    "academic_year": 0,
                },
            )
        ]

    sections = []

    introductory_text = document.page_content[
        :matches[0].start()
    ].strip()

    if introductory_text:

        sections.append(
            Document(
                page_content=introductory_text,
                metadata={
                    **document.metadata,
                    "academic_year": 0,
                },
            )
        )

    for index, match in enumerate(matches):

        start = match.start()

        end = (
            matches[index + 1].start()
            if index + 1 < len(matches)
            else len(document.page_content)
        )

        section_text = document.page_content[start:end].strip()

        sections.append(
            Document(
                page_content=section_text,
                metadata={
                    **document.metadata,
                    "academic_year": int(match.group(1)),
                },
            )
        )

    return sections


def create_chunks(
    documents: list[Document],
) -> list[Document]:
    """Create searchable chunks with programme and year context."""

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\n\n", "\n", " ", ""],
    )

    chunks = []

    for document in documents:

        sections = split_academic_sections(document)

        for section in sections:

            section_chunks = splitter.split_documents([section])

            for chunk in section_chunks:

                # Skip headings that contain no searchable information.
                if chunk.page_content.strip() == "Program Content: */**":
                    continue

                programme = chunk.metadata["programme"]
                year = chunk.metadata["academic_year"]

                context = f"Programme: {programme}"

                if year > 0:
                    context += f"\nAcademic year: {year}"

                chunk.page_content = (
                    f"{context}\n\n{chunk.page_content}"
                )

                chunk.metadata["chunk_id"] = (
                    f"chunk_{len(chunks) + 1:04d}"
                )

                chunks.append(chunk)

    return chunks


if __name__ == "__main__":

    documents = load_pdf_documents()
    chunks = create_chunks(documents)

    print("\n=== DOCUMENT CHUNKING SUMMARY ===")
    print(f"Loaded page documents: {len(documents)}")
    print(f"Generated chunks: {len(chunks)}")

    print("\n=== CHUNK INVENTORY ===")

    for chunk in chunks:

        metadata = chunk.metadata

        print(
            f"{metadata['chunk_id']} | "
            f"{metadata['source']} | "
            f"Page {metadata['page']:02d} | "
            f"{metadata['programme']} | "
            f"Year {metadata['academic_year']} | "
            f"{len(chunk.page_content)} characters"
        )

    print("\n=== SAMPLE ACADEMIC CHUNK ===")

    sample = next(
        (
            chunk for chunk in chunks
            if chunk.metadata["source"] == HANDBOOK_NAME
            and chunk.metadata["page"] == 7
            and chunk.metadata["academic_year"] == 1
        ),
        None,
    )

    assert sample is not None, "Expected academic chunk missing."

    print(f"Metadata: {sample.metadata}")
    print(sample.page_content)

    assert chunks, "No chunks generated."

    print("\nDocument chunking test: PASS")
