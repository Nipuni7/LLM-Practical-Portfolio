"""University knowledge search tool for the Cognivex AI agent."""

from langchain_core.tools import tool

from cognivex.rag.university_retriever import (
    search_university_documents,
)


@tool
def search_university_knowledge(question: str) -> str:
    """Search university documents for academic and student information.

    Use this tool for questions about degree programmes, modules,
    university facilities, student services, clubs and societies.

    Returns retrieved document evidence with source filenames,
    page numbers and chunk identifiers. Use only relevant evidence
    when answering the user's question.
    """

    question = question.strip()

    if not question:
        return "Error: The university question cannot be empty."

    try:
        return search_university_documents(
            question,
            k=4,
        )

    except Exception as error:
        return (
            "Error: University knowledge search failed. "
            f"Error type: {type(error).__name__}."
        )
