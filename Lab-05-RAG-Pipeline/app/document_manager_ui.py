"""Streamlit interface for managing university PDF documents."""

import streamlit as st

from document_manager import (
    MAX_FILE_SIZE_MB,
    list_active_documents,
    update_knowledge_base,
)

from knowledge_base import get_active_knowledge_base


PROTECTED_DOCUMENTS = {
    "nsbm_computing_awards_handbook.pdf",
    "nsbm_international_course_guidebook.pdf",
}


def process_update(uploads=None, remove_names=None):
    """Update the knowledge base and refresh the interface."""

    try:
        with st.spinner(
            "Processing documents and rebuilding the knowledge base..."
        ):
            result = update_knowledge_base(
                uploads=uploads,
                remove_names=remove_names,
            )

    except Exception as error:
        st.error(f"Document update failed: {error}")
        return

    st.session_state["document_update_notice"] = (
        f"Knowledge base updated successfully. "
        f"{result['document_count']} documents and "
        f"{result['record_count']} searchable chunks are available."
    )

    st.session_state["upload_revision"] = (
        st.session_state.get("upload_revision", 0) + 1
    )

    st.session_state.pop("messages", None)

    st.rerun()


def render_document_manager():
    """Display the active document collection and update controls."""

    active = get_active_knowledge_base()
    documents = list_active_documents()

    st.subheader("Document Manager")

    st.caption(
        "Upload university-related PDF documents to extend "
        "the assistant's knowledge base."
    )

    notice = st.session_state.pop(
        "document_update_notice", None
    )

    if notice:
        st.success(notice)

    st.metric("Active PDF documents", len(documents))

    with st.expander("Active knowledge base"):
        st.caption(f"Version: {active['version']}")

        for document in documents:

            filename = document["filename"]

            st.markdown(f"**{filename}**")

            status = (
                "Protected source"
                if filename.casefold() in PROTECTED_DOCUMENTS
                else "Uploaded document"
            )

            st.caption(
                f"{document['size_mb']:.2f} MB | {status}"
            )

    st.markdown("#### Upload documents")

    st.caption(
        f"PDF only. Maximum {MAX_FILE_SIZE_MB} MB per file. "
        "Searchable text is required."
    )

    revision = st.session_state.get("upload_revision", 0)

    uploaded_files = st.file_uploader(
        "Choose PDF documents",
        type=["pdf"],
        accept_multiple_files=True,
        key=f"university_pdf_upload_{revision}",
    )

    if st.button(
        "Add documents and rebuild",
        type="primary",
        disabled=not uploaded_files,
        use_container_width=True,
    ):

        uploads = [
            (file.name, file.getvalue())
            for file in uploaded_files
        ]

        process_update(uploads=uploads)

    st.markdown("#### Manage uploaded documents")

    removable_documents = [
        document["filename"]
        for document in documents
        if document["filename"].casefold()
        not in PROTECTED_DOCUMENTS
    ]

    if removable_documents:

        selected = st.multiselect(
            "Select documents to remove",
            options=removable_documents,
            key=f"remove_documents_{revision}",
        )

        confirmed = st.checkbox(
            "Confirm removal from the active knowledge base",
            key=f"confirm_removal_{revision}",
        )

        if st.button(
            "Remove selected documents",
            disabled=not selected or not confirmed,
            use_container_width=True,
        ):
            process_update(remove_names=selected)

    else:
        st.caption("No removable uploaded documents.")

    st.divider()

    if st.button(
        "Rebuild knowledge base",
        use_container_width=True,
    ):
        process_update()

    st.caption(
        "The original university documents are protected. "
        "A new index becomes active only after successful verification."
    )
