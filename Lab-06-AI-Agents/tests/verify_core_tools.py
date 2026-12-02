import os
import re
import sys
import platform
from datetime import datetime
from pathlib import Path
from uuid import uuid4

root = Path("Lab-06-AI-Agents").resolve()
sys.path.insert(0, str(root / "src"))

from cognivex.tools.date_time_tool import get_current_datetime
from cognivex.tools.file_search_tool import search_files
from cognivex.tools.file_creation_tool import create_text_file
from cognivex.tools.system_info_tool import get_system_information

fixture = root / "data" / "generated" / "search_fixture"
output_directory = root / "data" / "generated"

results = []


def verify(test_id, description, condition):
    status = "PASS" if condition else "FAIL"
    results.append((test_id, description, status))
    print(f"{test_id} | {description}: {status}")


# 1. Date and time
print("\n=== DATE AND TIME TOOL ===")

before = datetime.now().astimezone()
date_result = get_current_datetime.invoke({})
after = datetime.now().astimezone()

print(date_result)

verify(
    "DT-01",
    "Correct local date",
    any(
        f"Date: {value:%Y-%m-%d}" in date_result
        for value in (before, after)
    ),
)

verify(
    "DT-02",
    "Correct day",
    any(
        f"Day: {value:%A}" in date_result
        for value in (before, after)
    ),
)

time_match = re.search(
    r"Time: (\d{2}:\d{2}:\d{2} [AP]M)",
    date_result,
)

valid_time = False

if time_match:
    reported_time = datetime.strptime(
        time_match.group(1), "%I:%M:%S %p"
    ).time()

    for reference in (before, after):
        reported = datetime.combine(
            reference.date(),
            reported_time,
            tzinfo=reference.tzinfo,
        )

        if abs((reported - reference).total_seconds()) <= 5:
            valid_time = True

verify("DT-03", "Correct local time", valid_time)

verify(
    "DT-04",
    "Correct timezone offset",
    after.strftime("%z") in date_result,
)


# 2. File search
print("\n=== FILE SEARCH TOOL ===")

pdf_result = search_files.invoke({
    "directory": str(fixture),
    "filename": "",
    "extension": ".pdf",
})

print(pdf_result)

verify(
    "FS-01",
    "Find both PDF files",
    "Found 2 matching file(s)" in pdf_result
    and "sample_lecture.pdf" in pdf_result
    and "sample_assignment.pdf" in pdf_result
    and "student_notes.txt" not in pdf_result
    and "sample_script.py" not in pdf_result,
)

name_result = search_files.invoke({
    "directory": str(fixture),
    "filename": "student_notes",
    "extension": "",
})

print(name_result)

verify(
    "FS-02",
    "Search by filename",
    "Found 1 matching file(s)" in name_result
    and "student_notes.txt" in name_result,
)

no_match = search_files.invoke({
    "directory": str(fixture),
    "filename": "",
    "extension": ".xlsx",
})

print(no_match)

verify(
    "FS-03",
    "Handle no matching files",
    no_match == "No matching files found.",
)

missing_directory = search_files.invoke({
    "directory": str(fixture / uuid4().hex),
    "filename": "",
    "extension": ".pdf",
})

verify(
    "FS-04",
    "Handle missing directory",
    missing_directory.startswith("Directory not found:"),
)


# 3. File creation
print("\n=== FILE CREATION TOOL ===")

filename = f"tool_test_{uuid4().hex[:8]}.txt"
target = output_directory / filename

creation_result = create_text_file.invoke({
    "filename": filename,
    "content": "Hello World",
})

print(creation_result)

verify(
    "FC-01",
    "Create text file",
    creation_result.startswith("File created successfully:")
    and target.is_file(),
)

verify(
    "FC-02",
    "Verify actual file content",
    target.is_file()
    and target.read_text(encoding="utf-8") == "Hello World",
)

overwrite_result = create_text_file.invoke({
    "filename": filename,
    "content": "Replacement content",
})

print(overwrite_result)

verify(
    "FC-03",
    "Prevent overwriting",
    overwrite_result.startswith("Error: File already exists:")
    and target.is_file()
    and target.read_text(encoding="utf-8") == "Hello World",
)

invalid_path = create_text_file.invoke({
    "filename": "../outside.txt",
    "content": "Invalid path test",
})

verify(
    "FC-04",
    "Reject directory traversal",
    invalid_path.startswith("Error:"),
)

invalid_extension = create_text_file.invoke({
    "filename": "invalid.exe",
    "content": "Invalid extension test",
})

verify(
    "FC-05",
    "Reject unsupported extension",
    invalid_extension.startswith("Error:"),
)


# 4. System information
print("\n=== SYSTEM INFORMATION TOOL ===")

system_result = get_system_information.invoke({})

print(system_result)

expected_os = (
    "Windows 11"
    if sys.getwindowsversion().build >= 22000
    else "Windows 10"
)

verify(
    "SI-01",
    "Correct operating system",
    f"Operating System: {expected_os}" in system_result,
)

verify(
    "SI-02",
    "Correct processor information",
    bool(platform.processor())
    and f"Processor: {platform.processor()}" in system_result,
)

verify(
    "SI-03",
    "Correct logical CPU count",
    f"Logical CPU Cores: {os.cpu_count()}" in system_result,
)

ram_match = re.search(
    r"Installed RAM: (\d+(?:\.\d+)?) GB",
    system_result,
)

verify(
    "SI-04",
    "Valid physical RAM value",
    ram_match is not None
    and float(ram_match.group(1)) > 0,
)


# Final summary
print("\n=== FUNCTIONAL TEST SUMMARY ===")

for test_id, description, status in results:
    print(f"{test_id} | {status} | {description}")

passed = sum(status == "PASS" for _, _, status in results)
failed = len(results) - passed

print(f"\nTotal tests: {len(results)}")
print(f"Passed: {passed}")
print(f"Failed: {failed}")

if failed:
    raise SystemExit(1)

print("CORE TOOLS VERIFICATION: PASS")
