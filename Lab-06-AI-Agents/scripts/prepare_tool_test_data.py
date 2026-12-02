from pathlib import Path

root = Path("Lab-06-AI-Agents").resolve()
folder = root / "data" / "generated" / "search_fixture"
folder.mkdir(parents=True, exist_ok=True)


def create_sample_pdf(path, text):
    stream = f"BT /F1 12 Tf 50 750 Td ({text}) Tj ET".encode()

    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
        b"<< /Length " + str(len(stream)).encode() + b" >>\nstream\n" + stream + b"\nendstream",
    ]

    document = bytearray(b"%PDF-1.4\n")
    offsets = [0]

    for index, obj in enumerate(objects, 1):
        offsets.append(len(document))
        document.extend(f"{index} 0 obj\n".encode())
        document.extend(obj + b"\nendobj\n")

    xref = len(document)
    document.extend(b"xref\n0 6\n0000000000 65535 f \n")

    for offset in offsets[1:]:
        document.extend(f"{offset:010d} 00000 n \n".encode())

    document.extend(
        f"trailer\n<< /Size 6 /Root 1 0 R >>\n"
        f"startxref\n{xref}\n%%EOF\n".encode()
    )

    with path.open("xb") as file:
        file.write(document)


pdf_files = {
    "sample_lecture.pdf": "Synthetic lecture document",
    "sample_assignment.pdf": "Synthetic assignment document",
}

for name, text in pdf_files.items():
    path = folder / name

    if not path.exists():
        create_sample_pdf(path, text)

text_files = {
    "student_notes.txt": "Synthetic student notes.",
    "sample_script.py": "# Synthetic Python search fixture\n",
}

for name, content in text_files.items():
    path = folder / name

    if not path.exists():
        with path.open("x", encoding="utf-8") as file:
            file.write(content)

print("=== TEST FIXTURE INVENTORY ===")

files = sorted(p for p in folder.iterdir() if p.is_file())

for path in files:
    print(f"{path.name}: {path.stat().st_size} bytes")

assert len(files) == 4
assert len(list(folder.glob("*.pdf"))) == 2
assert len(list(folder.glob("*.txt"))) == 1
assert len(list(folder.glob("*.py"))) == 1

print("\nTotal test files: 4")
print("PDF files: 2")
print("Text files: 1")
print("Python files: 1")
print("TEST DATA PREPARATION: PASS")
