
"""LangChain memory search tool for Cognivex AI.

PUSL3205 - Lab 06 - Part B
"""

from langchain_core.tools import tool

from cognivex.memory.sqlite_memory import search_interactions


@tool
def search_conversation_memory(keyword: str) -> str:
    """Search previously saved conversations using a keyword.

    Use this tool when the user asks about something
    discussed or remembered in an earlier interaction.
    """

    # Expand known arithmetic-related keyword variants.
    # Preserve the original literal search for other terms.
    normalized_keyword = keyword.strip().casefold()

    arithmetic_variants = (
        "calculate",
        "calculation",
        "calculated",
        "calculations",
    )

    search_terms = [keyword]

    if normalized_keyword in arithmetic_variants:
        search_terms.extend(
            term
            for term in arithmetic_variants
            if term != normalized_keyword
        )

    # Normalize personal-name queries to a common search term.
    name_variants = (
        "name",
        "my name",
        "your name",
        "user name",
        "user's name",
        "what is my name",
    )

    if normalized_keyword.rstrip("?").strip() in name_variants:
        search_terms = ["my name is"]

    # Merge matching records without duplicate memory IDs.
    matched_records = {}

    for term in search_terms:
        for item in search_interactions(
            keyword=term,
            limit=5,
        ):
            matched_records[item["id"]] = item

    # Return the five most recent matching interactions.
    results = sorted(
        matched_records.values(),
        key=lambda item: item["id"],
        reverse=True,
    )[:5]

    if not results:
        return "No matching conversation memories found."

    formatted_results = []

    for item in results:
        formatted_results.append(
            f"Memory ID: {item['id']}\n"
            f"User: {item['user_message']}\n"
            f"Assistant: {item['assistant_response']}\n"
            f"Timestamp: {item['created_at']}"
        )

    return "\n\n".join(formatted_results)


if __name__ == "__main__":
    result = search_conversation_memory.invoke(
        {"keyword": "25"}
    )

    print(result)
