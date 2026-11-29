# System Architecture

## 1. Architecture Overview

UniGuide AI follows a local Retrieval-Augmented Generation
architecture with separate document ingestion and online
question-answering stages.

## 2. Document Ingestion and Indexing

```mermaid
flowchart TD
    A[University PDFs] --> C[PDF Processing]
    B[Uploaded PDFs] --> V[Validation and Duplicate Detection]
    V --> C
    C --> D[Text Extraction and Cleaning]
    D --> E[Chunking and Metadata]
    E --> F[Qwen3 Embeddings via Ollama]
    F --> G[Candidate ChromaDB Index]
    G --> H{Index Verification}
    H -->|Passed| I[Activate Knowledge Base]
    H -->|Failed| J[Retain Existing Active Index]
```

Uploaded documents are validated before indexing.
Candidate knowledge-base versions are verified before
activation, reducing the risk of replacing a working
index with an invalid one.

## 3. Online Question Answering

```mermaid
flowchart TD
    A[User Question] --> B[CLI or Streamlit]
    B --> C[Query Decomposition]
    C --> D[Programme and Year Filtering]
    D --> E[Semantic Retrieval]
    K[(Active ChromaDB Index)] --> E
    E --> F[Retrieved Evidence and Prompt]
    F --> G[Llama 3.2 via Ollama]
    G --> H{Response Validation}
    H -->|Accepted| I[Answer and Source References]
    H -->|Rejected or Insufficient Evidence| J[Abstention Response]
    I --> L[Display Response and Performance]
    J --> L
    L --> M[Session Results Logging]
    M --> N[Download Results in Streamlit]
```

The application retrieves relevant document chunks and
passes them to the local language model as context.

Generated citation identifiers are checked against the
retrieved sources before the response is accepted.

Citation validation does not guarantee semantic
faithfulness or factual correctness.

## 4. Component Responsibilities

| Component | Responsibility |
| --- | --- |
| config.py | Model and retrieval configuration |
| ingest.py | PDF extraction, cleaning and chunking |
| build_index.py | Embedding generation and vector indexing |
| knowledge_base.py | Knowledge-base version verification and activation |
| document_manager.py | PDF validation and document management |
| rag_pipeline.py | Retrieval, generation and response validation |
| app/streamlit_app.py | Interactive question-answering interface |
| app/document_manager_ui.py | Document-management controls |
| results_logger.py | Session-specific response logging |
| evaluate_rag.py | Benchmark execution and evaluation |
| generate_figures.py | Reproducible evaluation visualisations |

## 5. Design Considerations

The system uses local language and embedding models to
avoid dependence on an external commercial LLM API.

Document metadata supports source referencing and helps
distinguish information from different academic programmes.

Versioned indexing provides a safer update mechanism,
although previous versions may retain removed documents.

The architecture represents an educational prototype.
It does not include production authentication, encrypted
result storage or formal claim-level evidence verification.
