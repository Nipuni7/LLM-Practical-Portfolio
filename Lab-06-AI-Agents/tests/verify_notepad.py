import sys
import hashlib
from pathlib import Path

root = Path("Lab-06-AI-Agents").resolve()
sys.path.insert(0, str(root / "src"))

from cognivex.tools.notepad_tool import (
    write_to_notepad,
    find_notepad_windows,
    matches_document,
    OUTPUT_DIRECTORY,
)

results = []


def verify(test_id, description, condition):
    status = "PASS" if condition else "FAIL"
    results.append((test_id, description, status))
    print(f"{test_id} | {description}: {status}")

    if not condition:
        raise AssertionError(f"{test_id} failed.")


def file_snapshot():
    return {
        path.name: hashlib.sha256(path.read_bytes()).hexdigest()
        for path in OUTPUT_DIRECTORY.glob("*.txt")
        if path.is_file()
    }


print("Notepad module import: PASS")

print("\n=== INPUT VALIDATION ===")

invalid_cases = [
    ("NP-01", "", "Error: Text cannot be empty."),
    ("NP-02", "   ", "Error: Text cannot be empty."),
    ("NP-03", "A" * 2001, "Error: Text exceeds"),
    ("NP-04", "Hello\nStudents", "Error: Only printable ASCII"),
]

initial_files = file_snapshot()

for test_id, text, expected in invalid_cases:
    response = write_to_notepad.invoke({"text": text})
    print(response)

    verify(
        test_id,
        "Reject invalid input",
        response.startswith(expected),
    )

verify(
    "NP-05",
    "Invalid inputs create no files",
    file_snapshot() == initial_files,
)

print("\n=== EXISTING DOCUMENT SNAPSHOT ===")

existing_windows = {
    window._hWnd: window.title
    for window in find_notepad_windows()
}

print("Existing Notepad windows:", len(existing_windows))

before_files = file_snapshot()

print("\n=== DEDICATED NOTEPAD APPLICATION TEST ===")
print("Do not use the keyboard or mouse.")

response = write_to_notepad.invoke({
    "text": "Hello Students"
})

print("Tool response:", response)

verify(
    "NP-06",
    "Notepad execution succeeds",
    response.startswith(
        "Text entered and verified in Notepad: Hello Students"
    ),
)

after_files = file_snapshot()

new_files = set(after_files) - set(before_files)

verify(
    "NP-07",
    "Exactly one dedicated document created",
    len(new_files) == 1,
)

filename = next(iter(new_files))
target = OUTPUT_DIRECTORY / filename

verify(
    "NP-08",
    "Actual saved content matches requested text",
    target.read_text(encoding="utf-8-sig") == "Hello Students",
)

windows = find_notepad_windows()

target_windows = [
    window
    for window in windows
    if matches_document(window, filename)
]

verify(
    "NP-09",
    "Correct Notepad document identified",
    len(target_windows) == 1,
)

verify(
    "NP-10",
    "Existing generated files remain unchanged",
    all(
        after_files.get(name) == digest
        for name, digest in before_files.items()
    ),
)

current_windows = {
    window._hWnd: window.title
    for window in windows
}

if existing_windows:
    verify(
        "NP-11",
        "Existing Notepad window titles remain unchanged",
        all(
            current_windows.get(handle) == title
            for handle, title in existing_windows.items()
        ),
    )
else:
    print("NP-11: SKIPPED - No existing windows to compare.")

print("\n=== VERIFIED DOCUMENT ===")
print("Filename:", filename)
print("Content:", target.read_text(encoding="utf-8-sig"))
print("File size:", target.stat().st_size, "bytes")

print("\n=== FINAL TEST SUMMARY ===")

for test_id, description, status in results:
    print(f"{test_id} | {status} | {description}")

passed = sum(status == "PASS" for _, _, status in results)
failed = len(results) - passed

print(f"\nExecuted tests: {len(results)}")
print(f"Passed: {passed}")
print(f"Failed: {failed}")

if failed:
    raise SystemExit(1)

print("NOTEPAD FUNCTIONAL VERIFICATION: PASS")
