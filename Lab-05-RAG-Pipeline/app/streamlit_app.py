
"""Streamlit interface for the university RAG assistant."""

import re
import sys
from pathlib import Path
from uuid import uuid4

import streamlit as st


# Make the shared RAG modules available to the application.
PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from config import (
    DOCUMENT_DIR,
    LLM_MODEL,
    EMBEDDING_MODEL,
    TOP_K,
)

from knowledge_base import get_active_knowledge_base
from document_manager import list_active_documents
from document_manager_ui import render_document_manager

from results_logger import (
    save_result,
    read_results,
    clear_results,
)

from rag_pipeline import (
    create_vector_store,
    create_language_model,
    answer_question,
)


st.set_page_config(
    page_title="UniGuide AI",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)


# Application styling.
st.markdown(
    """
    <style>
        .block-container {
            max-width: 1050px;
            padding-top: 2rem;
            padding-bottom: 2rem;
        }

        .app-header {
            background: #142D43;
            color: white;
            padding: 25px;
            border-radius: 14px;
            margin-bottom: 24px;
        }

        .app-header h1 {
            color: white;
            margin: 0;
            font-size: 32px;
        }

        .app-header p {
            color: #CBD5E1;
            margin-top: 8px;
            margin-bottom: 0;
        }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_resource
def initialise_rag(version, vector_db_dir):
    """Load the existing vector index and language model."""

    vector_store = create_vector_store(vector_db_dir)
    language_model = create_language_model()

    return vector_store, language_model


def display_answer(result: dict) -> None:
    """Display a generated answer and supporting evidence."""

    if result["abstained"]:
        st.warning(result["answer"])
    else:
        answer = result["answer"]

        # Format plain module lists for better readability.
        answer = re.sub(
            r"(?m)^([A-Z]{2,4}\d{3}\.\d+[^\S\n]+[^\n]+)$",
            r"- \1",
            answer,
        )

        st.markdown(answer)

    if result["sources"]:
        with st.expander("Source references", expanded=True):
            for source in result["sources"]:
                st.markdown(
                    f"**[{source['source_id']}] "
                    f"{source['source']}**"
                )

                st.caption(
                    f"Page {source['page']} | "
                    f"{source['programme']} | "
                    f"{source['chunk_id']}"
                )

    with st.expander("Response performance"):
        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Retrieval",
            f"{result['retrieval_time']:.2f} s",
        )

        col2.metric(
            "Generation",
            f"{result['generation_time']:.2f} s",
        )

        col3.metric(
            "Total time",
            f"{result['total_time']:.2f} s",
        )

        st.write(
            "Retrieved chunks:",
            len(result["retrieved_sources"]),
        )

        st.write(
            "Abstained:",
            result["abstained"],
        )

        if result["metadata_filter"]:
            st.write("Applied metadata filter")
            st.json(result["metadata_filter"])

    with st.expander("Retrieved context details"):
        for source in result["retrieved_sources"]:
            st.write(
                f"{source['chunk_id']} | "
                f"Page {source['page']} | "
                f"Distance: {source['distance']:.6f}"
            )

        st.caption(
            "Distance scores represent vector distance, "
            "not answer accuracy or confidence."
        )


# Initialise session state.
if "results_session_id" not in st.session_state:
    st.session_state.results_session_id = uuid4().hex

if "messages" not in st.session_state:
    st.session_state.messages = []


# Sidebar configuration.
with st.sidebar:
    render_document_manager()
    st.divider()

    st.title("🎓 UniGuide AI")

    st.caption("University Knowledge Assistant")

    st.divider()

    st.subheader("Knowledge base")

    pdf_files = sorted(get_active_knowledge_base()["document_dir"].glob("*.pdf"))

    st.metric("Available PDF documents", len(pdf_files))

    for pdf_file in pdf_files:
        st.text(pdf_file.name)

    st.divider()

    st.subheader("System configuration")

    st.write("**Language model**")
    st.code(LLM_MODEL, language=None)

    st.write("**Embedding model**")
    st.code(EMBEDDING_MODEL, language=None)

    st.write("**Vector database:** ChromaDB")
    st.write(f"**Maximum retrieved chunks:** {TOP_K}")

    st.divider()

    st.subheader("Saved results")

    st.caption(
        "Completed responses are saved locally for this session. "
        "Avoid entering confidential or personal information."
    )

    try:
        saved_results = read_results(
            st.session_state.results_session_id
        )

        st.download_button(
            label="Download Results.txt",
            data=saved_results.encode("utf-8"),
            file_name="Results.txt",
            mime="text/plain",
            disabled=not saved_results,
            use_container_width=True,
        )

        if saved_results:
            confirm_clear = st.checkbox(
                "Confirm deletion of saved results",
                key="confirm_clear_results",
            )

            if st.button(
                "Clear saved results",
                disabled=not confirm_clear,
                use_container_width=True,
            ):
                clear_results(
                    st.session_state.results_session_id
                )

                st.rerun()

        else:
            st.caption("No results saved yet.")

    except OSError:
        st.warning("Saved results are currently unavailable.")

    st.caption(
        "Clearing the chat does not delete saved results."
    )

    st.divider()

    if st.button("Clear chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

    st.caption(
        "Answers are based on indexed documents. "
        "Verify important academic information "
        "against official university sources."
    )


# Main application header.
st.markdown(
    """
    <div class="app-header">
        <h1>UniGuide AI</h1>
        <p>Intelligent University Knowledge Assistant</p>
    </div>
    """,
    unsafe_allow_html=True,
)


# Connect to the existing RAG pipeline.
try:
    active = get_active_knowledge_base()
    vector_store, language_model = initialise_rag(
        active["version"],
        str(active["vector_db_dir"]),
    )

except Exception as error:
    st.error(
        "Unable to initialise the RAG assistant. "
        "Check the vector database and Ollama service."
    )

    st.code(str(error))
    st.stop()


st.caption(
    "Retrieval-Augmented Generation | "
    "Local LLM | Document-grounded answers"
)


# Example questions for new sessions.
selected_question = None

if not st.session_state.messages:
    st.subheader("How can I help you?")

    st.write(
        "Ask questions about degree programmes, "
        "academic modules and university information."
    )

    examples = [
        "What modules are offered in Year 1 of "
        "Management Information Systems?",

        "What are the module codes, module names "
        "and credit values for Year 2 of "
        "Software Engineering?",

        "What is the exact tuition fee for the "
        "Software Engineering degree programme in 2035?",
    ]

    st.markdown("**Try an example question**")

    for index, example in enumerate(examples):
        if st.button(
            example,
            key=f"example_{index}",
            use_container_width=True,
        ):
            selected_question = example


# Display previous messages.
for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        if message["role"] == "user":
            st.markdown(message["content"])

        elif "result" in message:
            display_answer(message["result"])

        else:
            st.error(message["content"])


# Accept a new question.
typed_question = st.chat_input(
    "Ask a university-related question..."
)

question = typed_question or selected_question


if question and question.strip():

    question = question.strip()

    st.session_state.messages.append(
        {
            "role": "user",
            "content": question,
        }
    )

    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):

        try:
            with st.spinner(
                "Retrieving documents and generating an answer..."
            ):
                result = answer_question(
                    question,
                    vector_store,
                    language_model,
                )

            display_answer(result)

            logging_successful = False

            try:
                save_result(
                    result,
                    active["version"],
                    st.session_state.results_session_id,
                )

                logging_successful = True

            except OSError:
                st.warning(
                    "The answer was generated successfully, "
                    "but the results file could not be saved."
                )

            st.session_state.messages.append(
                {
                    "role": "assistant",
                    "result": result,
                }
            )

            if logging_successful:
                st.rerun()

        except Exception as error:
            error_message = (
                "Unable to generate an answer. "
                "Please check that Ollama is running "
                "and try again."
            )

            st.error(error_message)

            with st.expander("Technical error details"):
                st.code(str(error))

            st.session_state.messages.append(
                {
                    "role": "assistant",
                    "content": error_message,
                }
            )
