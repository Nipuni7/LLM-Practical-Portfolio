import sys
from pathlib import Path

root = Path("Lab-06-AI-Agents").resolve()
sys.path.insert(0, str(root / "src"))

from cognivex.tools.file_search_tool import search_files

fixture = root / "data" / "generated" / "search_fixture"

tests = [
    ("FS-R01", "", "", ".pdf",
     "Error: Please specify the directory"),

    ("FS-R02", "   ", "", ".pdf",
     "Error: Please specify the directory"),

    ("FS-R03", str(fixture), "", ".pdf",
     "Found 2 matching file(s)"),

    ("FS-R04", str(fixture), "student_notes", "",
     "Found 1 matching file(s)"),

    ("FS-R05", str(fixture), "", ".xyz",
     "No matching files found."),

    ("FS-R06", str(fixture / "missing_folder"), "", ".pdf",
     "Directory not found:"),

    ("FS-R07", str(fixture), "", "",
     "Provide a filename or extension"),
]

passed = 0

print("=== FILE SEARCH REGRESSION TESTING ===")

for test_id, directory, filename, extension, expected in tests:
    result = search_files.invoke({
        "directory": directory,
        "filename": filename,
        "extension": extension,
    })

    print(f"\n{test_id}: {result}")

    assert result.startswith(expected), f"{test_id} failed"

    if test_id == "FS-R03":
        assert "sample_assignment.pdf" in result
        assert "sample_lecture.pdf" in result

    if test_id == "FS-R04":
        assert "student_notes.txt" in result

    passed += 1
    print(f"{test_id}: PASS")

print("\n=== FINAL SUMMARY ===")
print(f"Executed: {len(tests)}")
print(f"Passed: {passed}")
print(f"Failed: {len(tests) - passed}")
print("FILE SEARCH REGRESSION: PASS")
