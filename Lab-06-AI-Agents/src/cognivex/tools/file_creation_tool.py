
"""File Creation Tool for Cognivex AI.

PUSL3205 - Lab 06 - Part A
Creates text files with user-provided content.
"""

from pathlib import Path

from langchain_core.tools import tool


# Restrict file creation to the project's test directory.
PROJECT_ROOT = Path(__file__).resolve().parents[3]
OUTPUT_DIRECTORY = PROJECT_ROOT / "data" / "generated"


@tool
def create_text_file(
    filename: str,
    content: str,
) -> str:
    """Create a new text file with user-provided content.

    Args:
        filename: Name of the text file, e.g. test.txt.
        content: Text to write into the file.
    """
    if not filename or not filename.strip():
        return "Error: Filename cannot be empty."

    filename = filename.strip()

    if Path(filename).name != filename:
        return "Error: Provide a filename without directories."

    if Path(filename).suffix.lower() != ".txt":
        return "Error: Only .txt files are supported."

    if len(content) > 10000:
        return "Error: Content exceeds the 10000-character limit."

    try:
        OUTPUT_DIRECTORY.mkdir(
            parents=True,
            exist_ok=True,
        )

        file_path = OUTPUT_DIRECTORY / filename

        # Exclusive creation prevents overwriting existing files.
        with file_path.open("x", encoding="utf-8") as file:
            file.write(content)

        return f"File created successfully: {file_path}"

    except FileExistsError:
        return f"Error: File already exists: {filename}"

    except OSError as exc:
        return f"File creation failed: {exc}"


if __name__ == "__main__":
    result = create_text_file.invoke(
        {
            "filename": "test.txt",
            "content": "Hello World",
        }
    )
    print(result)
