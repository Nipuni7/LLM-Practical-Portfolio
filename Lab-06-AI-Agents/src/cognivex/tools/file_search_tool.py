
"""File Search Tool for Cognivex AI.

PUSL3205 - Lab 06 - Part A
Searches for files by name or extension in a directory.
"""

from pathlib import Path

from langchain_core.tools import tool


@tool
def search_files(
    directory: str,
    filename: str = "",
    extension: str = "",
) -> str:
    """Search for files by filename or file extension.

    Use this tool to find files inside a specified directory.

    Args:
        directory: Full path of the directory to search.
        filename: Optional filename or partial name.
            Use an empty string when searching for all files
            of a particular type. Words such as Python, PDF,
            and text describe file types, not filenames,
            unless the user explicitly requests a filename.
        extension: Optional file extension, such as .py,
            .pdf, or .txt. For Python files, use ".py".
            For PDF files, use ".pdf".

    Example:
        To find all Python files in a directory:
        filename=""
        extension=".py"
    """
    if not directory or not directory.strip():
        return "Error: Please specify the directory to search."

    folder = Path(directory.strip()).expanduser()

    if not folder.exists():
        return f"Directory not found: {folder}"

    if not folder.is_dir():
        return f"Not a directory: {folder}"

    filename = filename.strip()
    extension = extension.strip()

    if not filename and not extension:
        return "Provide a filename or extension to search for."

    normalized_extension = extension.lower()

    if normalized_extension:
        normalized_extension = (
            "." + normalized_extension.lstrip(".")
        )

    matches = []

    try:
        for path in folder.rglob("*"):
            if not path.is_file():
                continue

            if filename and filename.lower() not in path.name.lower():
                continue

            if (
                normalized_extension
                and path.suffix.lower() != normalized_extension
            ):
                continue

            matches.append(str(path))

            if len(matches) >= 50:
                break

    except OSError as exc:
        return f"File search failed: {exc}"

    if not matches:
        return "No matching files found."

    return (
        f"Found {len(matches)} matching file(s):\n"
        + "\n".join(matches)
    )


if __name__ == "__main__":
    result = search_files.invoke(
        {
            "directory": "src",
            "filename": "",
            "extension": ".py",
        }
    )

    print(result)

