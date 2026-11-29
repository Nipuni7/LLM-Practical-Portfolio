# Lab 05 - Retrieval-Augmented Generation

## UniGuide AI - Intelligent University Knowledge Assistant

| Academic Information | Details |
| --- | --- |
| Module | PUSL3205 - Large Language Models and Generative AI |
| Laboratory | Lab 05 - Retrieval-Augmented Generation |


## 1. Project Overview

UniGuide AI is a local Retrieval-Augmented Generation (RAG)
application developed to answer questions using university
reference documents.

The application retrieves relevant information from PDF
documents and supplies it as context to a local language
model before generating an answer.

The project demonstrates the complete RAG workflow,
including document preparation, embedding generation,
persistent vector storage, semantic retrieval, answer
generation and experimental evaluation.

Both command-line and Streamlit interfaces are provided.

The application is an educational prototype and is not
an official university information service.

## 2. Practical Objectives

- Understand the architecture of a RAG system.
- Extract and preprocess information from PDF documents.
- Generate numerical text embeddings.
- Store and retrieve document chunks using ChromaDB.
- Integrate a local language model through Ollama.
- Develop an interactive document-based QA application.
- Support multiple PDFs and dynamic document uploads.
- Evaluate retrieval, answer quality and abstention.
- Analyse limitations and potential improvements.

## 3. Implemented Features

| Feature | Implementation |
| --- | --- |
| PDF processing | Text extraction, cleaning and chunking |
| Metadata management | Document, page, programme and academic year |
| Embeddings | Local Qwen3 embedding model |
| Vector database | Persistent ChromaDB storage |
| Semantic retrieval | Similarity search and metadata filtering |
| Multi-part questions | Query decomposition and combined retrieval |
| Answer generation | Local Llama 3.2 language model |
| Source references | Citation identifiers and document metadata |
| Response validation | Citation checks and abstention |
| User interface | Streamlit chat application |
| Command-line interface | Interactive question answering |
| Multiple documents | Retrieval across university PDFs |
| Dynamic uploads | Multiple PDF uploads through Streamlit |
| Document management | Validation, duplicate detection and removal |
| Index management | Verified, versioned knowledge-base updates |
| Results logging | Session-specific Results.txt files |
| Results download | Download and clear saved results |
| Performance monitoring | Retrieval, generation and total response time |
| Evaluation | Development benchmark and manual assessment |
| Reproducibility | Pinned dependencies and executed notebook |

## 4. Technology Stack

| Technology | Purpose |
| --- | --- |
| Python 3.12.10 | Application development |
| Ollama | Local model execution |
| Llama 3.2 3B | Answer generation |
| Qwen3 Embedding 0.6B | Text embeddings |
| LangChain | RAG pipeline integration |
| ChromaDB | Persistent vector storage |
| PyMuPDF | PDF text extraction |
| Streamlit | Interactive user interface |
| Pandas and NumPy | Data processing and evaluation |
| Matplotlib | Evaluation visualisations |
| Jupyter Notebook | Consolidated practical demonstrations |
| Git and GitHub | Version control and portfolio management |

## 5. Knowledge Base

The initial knowledge base contains two university
reference documents.

| Document | Searchable Pages | Chunks |
| --- | ---: | ---: |
| NSBM Computing Awards Handbook | 19 | 41 |
| NSBM International Course Guidebook | 20 | 40 |
| Total | 39 | 81 |

The handbook contains academic programme information,
including module codes, names and credit values.

The international course guidebook contains information
about programmes, foundation studies, student support
and campus facilities.

Document-specific preprocessing was applied where necessary
to improve the extraction of academic tables and
multi-column content.

The original PDFs are not included in the Git repository.
They must be obtained separately and placed in the
document directory using the filenames specified in
the installation instructions.

The publication dates and current validity of all
document information have not been independently verified.

## 6. Model and Retrieval Configuration

| Parameter | Value |
| --- | --- |
| Language model | llama3.2:3b |
| Embedding model | qwen3-embedding:0.6b |
| Embedding dimensions | 1024 |
| Chunk size | 1000 characters |
| Chunk overlap | 200 characters |
| Retrieval limit | 4 chunks |
| Temperature | 0.0 |
| Vector collection | university_knowledge |
| Maximum uploaded PDF size | 25 MB per file |

These settings were selected as practical baseline
configurations. They have not been established as optimal
through systematic hyperparameter optimisation.

Programme and academic-year prefixes may increase the
final chunk length beyond the configured splitting size.

## 7. System Architecture

The application separates document ingestion from
online question answering.

```mermaid
flowchart TD
    A[University PDFs] --> B[PDF Processing]
    U[Uploaded PDFs] --> V[Document Validation]
    V --> B
    B --> C[Chunking and Metadata]
    C --> D[Qwen3 Embeddings]
    D --> E[(ChromaDB Index)]
    Q[User Question] --> R[Query Processing]
    R --> S[Semantic Retrieval]
    E --> S
    S --> T[Retrieved Evidence and Prompt]
    T --> L[Llama 3.2]
    L --> X[Response Validation]
    X --> Y[Answer or Abstention]
    Y --> Z[Source References and Results Logging]
```

Detailed ingestion, index-management and question-answering
workflows are available in the
[System Architecture](docs/system_architecture.md).

## 8. Project Structure

The following structure shows the main project files
and supporting evidence.

```text
Lab-05-RAG-Pipeline/
|-- README.md
|-- .env.example
|-- requirements.txt
|-- requirements-lock.txt
|-- config.py
|-- ingest.py
|-- build_index.py
|-- knowledge_base.py
|-- document_manager.py
|-- rag_pipeline.py
|-- results_logger.py
|-- evaluate_rag.py
|-- evaluate_heldout.py
|-- generate_figures.py
|-- run_app.ps1
|
|-- app/
|   |-- streamlit_app.py
|   `-- document_manager_ui.py
|
|-- data/
|   |-- documents/
|   `-- evaluation/
|       |-- evaluation_questions.json
|       `-- heldout_questions.json
|
|-- notebooks/
|   `-- Lab05_RAG_Pipeline.ipynb
|
|-- docs/
|   |-- system_architecture.md
|   |-- technical_discussion.md
|   `-- individual_reflection.md
|
|-- results/
|   |-- evaluation/
|   `-- figures/
|
`-- screenshots/
```

The virtual environment, source PDFs, generated vector
indexes, active knowledge-base pointer and private
session logs are excluded from version control.

Runtime directories are created or populated during
local setup and application use.

## 9. Installation and Environment Setup

### 9.1 Prerequisites

- Windows with PowerShell.
- Python 3.12.
- Ollama installed and running.
- Access to the required university PDF documents.

### 9.2 Create the Virtual Environment

From the portfolio repository root:

```powershell
cd .\Lab-05-RAG-Pipeline

py -3.12 -m venv rag_env

.\rag_env\Scripts\Activate.ps1

python -m pip install -r requirements.txt

python -m pip check
```

The requirements files contain pinned versions of the
packages used during development.

### 9.3 Prepare the Ollama Models

```powershell
ollama pull llama3.2:3b

ollama pull qwen3-embedding:0.6b

ollama list
```

If the Ollama service is not already running, start
Ollama before executing the application.

### 9.4 Optional Environment Configuration

```powershell
Copy-Item .env.example .env
```

The default configuration uses:

```text
OLLAMA_BASE_URL=http://localhost:11434
LLM_MODEL=llama3.2:3b
EMBEDDING_MODEL=qwen3-embedding:0.6b
```

The environment file is optional when the default
configuration is suitable.

Changing the embedding model requires rebuilding the
vector index with the corresponding embeddings.

### 9.5 Prepare the Documents

Create the document directory if necessary.

```powershell
New-Item -ItemType Directory `
    -Path ".\data\documents" -Force
```

Place the two reference PDFs inside this directory
using the following filenames:

```text
NSBM_Computing_Awards_Handbook.pdf
NSBM_International_Course_Guidebook.pdf
```

The filenames are important because the ingestion
pipeline applies document-specific preprocessing.

### 9.6 Build the Initial Vector Index

For a fresh installation, run:

```powershell
python build_index.py
```

This prepares the documents, generates embeddings and
creates the initial persistent vector index.

For an existing versioned knowledge base, use the
application's rebuild control to update the active index.

## 10. Running the Application

Run the following commands from the Lab-05-RAG-Pipeline
directory with the virtual environment activated.

### 10.1 Command-Line Interface

```powershell
python rag_pipeline.py
```

Enter a university-related question to receive an answer
based on the available documents.

Enter `exit` to end the session.

### 10.2 Streamlit Application

```powershell
.\run_app.ps1
```

Alternatively:

```powershell
python -m streamlit run app/streamlit_app.py --server.maxUploadSize=25
```

Open the local URL displayed in the terminal.

The application provides a chat interface, source
references, document-management controls, response
measurements and downloadable session results.

## 11. Example Questions

### Academic Information

- What are the Year 1 Management Information Systems modules?
- How many credits is the Year 3 Software Engineering internship worth?
- Is Cryptography a core or elective Computer Science module?

### Student Services

- What is the duration of the foundation programme?
- What accommodation facilities are described for female students?
- When are students provided with LMS login credentials?

### Multiple-Document Question

What is the duration of the foundation programme,
and how many credits is the Year 3 Software Engineering
internship worth?

### Unsupported Question

What is the exact tuition fee for Software Engineering
in 2035?

The final question tests whether the application
abstains when the required information is unavailable.

Generated responses may vary between executions.

## 12. Document Management

The Streamlit document manager allows users to:

- View active documents.
- Upload multiple PDF files.
- Validate uploaded files.
- Reject duplicate content and conflicting filenames.
- Rebuild the knowledge base.
- Remove uploaded documents from the active knowledge base.

Uploaded PDFs must contain searchable text and satisfy
the configured file-size and filename restrictions.

The two original university documents are protected
against removal through the document-management interface.

A candidate knowledge-base version is prepared and
verified before activation.

If an update fails before activation, the existing
active version remains available.

Removing a document from the active knowledge base
does not permanently erase it from retained versions.

## 13. Results Logging and Download

The application records completed question-answering
interactions in session-specific Results.txt files.

Recorded information includes:

- Timestamp and knowledge-base version.
- User question and generated answer.
- Source references and page numbers.
- Retrieval, generation and total response time.
- Number of retrieved chunks.
- Abstention status.

Streamlit users can download or clear their current
session's saved results.

Clearing the chat does not automatically delete
previously saved results.

Logs are stored locally and excluded from Git.
They are not encrypted and should not contain
confidential information.

## 14. Consolidated Jupyter Notebook

The
[Lab 05 RAG Notebook](notebooks/Lab05_RAG_Pipeline.ipynb)
demonstrates the main stages of the RAG pipeline using
the existing project functions.

It includes environment verification, document loading,
chunking, embedding generation, vector retrieval,
answer generation, multiple-document questions,
abstention and evaluation visualisations.

| Notebook Verification | Result |
| --- | ---: |
| Total cells | 35 |
| Markdown cells | 20 |
| Executed code cells | 15/15 |
| Execution errors | 0 |
| Missing code outputs | 0 |
| Embedded evaluation figures | 3 |

The notebook contains actual execution outputs and
preserved experimental results.

To execute it in VS Code, select the Python interpreter
from the rag_env virtual environment.

The required documents, active index and Ollama models
must be available before execution.

Successful execution does not establish that every
generated answer is factually correct.

## 15. Evaluation Methodology

A development benchmark containing 20 questions was
prepared using the two university reference documents.

| Question Category | Count |
| --- | ---: |
| Academic information | 6 |
| Student services | 4 |
| Multiple-document questions | 3 |
| Paraphrased questions | 3 |
| Unsupported questions | 4 |
| Total | 20 |

The benchmark contains 16 answerable questions and
four unsupported questions.

The following measures were considered:

- Retrieval page recall.
- Citation page recall.
- Abstention decision accuracy.
- Answerable question response rate.
- Unsupported question rejection rate.
- Response latency.
- Manual factual correctness and completeness.

Retrieval page recall measures the proportion of
expected source pages retrieved.

Citation page recall measures the proportion of
expected source pages cited in the final response.

Neither measure independently establishes semantic
citation faithfulness.

The benchmark was reused during development and is
not an independent held-out test dataset.

The evaluation questions are available in
[evaluation_questions.json](data/evaluation/evaluation_questions.json).

## 16. Original Pipeline Results

| Metric | Result |
| --- | ---: |
| Completed evaluations | 20/20 |
| Execution errors | 0 |
| Retrieval page recall | 100.00% |
| Citation page recall | 68.75% |
| Abstention decision accuracy | 75.00% |
| Answerable question response rate | 68.75% |
| Unsupported question rejection rate | 100.00% |
| Mean total response time | 1.66 seconds |

The results show that all expected source pages were
retrieved for the selected answerable questions.

However, the generation stage did not consistently
produce complete and correctly cited answers.

![Original RAG pipeline performance](results/figures/01_rag_pipeline_performance.png)

### 16.1 Manual Answer Quality

| Metric | Result |
| --- | ---: |
| Mean factual correctness | 64.58% |
| Mean answer completeness | 67.50% |
| Mean correct fact coverage | 63.33% |
| Fully correct requested facts | 8/16 |
| Fully correct requested facts rate | 50.00% |

The manual assessment focuses on requested facts.

Incorrect abstentions receive zero for the relevant
manual quality measures.

Additional generated claims were not comprehensively
assessed through formal claim-level verification.

The assessment was not independently reviewed.

![Manual answer quality](results/figures/02_manual_answer_quality.png)

## 17. Comparative Generation Experiments

Two additional generation approaches were investigated:
prompt refinement and structured JSON output.

The revised-prompt experiment achieved eight correct
abstention decisions across 14 selected questions.

Because this experiment used a selected subset, its
results should not be directly compared with the full
20-question benchmark as equivalent test scores.

The structured-output approach was evaluated using
the same 20-question development benchmark.

| Metric | Original RAG | Structured RAG |
| --- | ---: | ---: |
| Retrieval page recall | 100.00% | 100.00% |
| Citation page recall | 68.75% | 56.25% |
| Abstention decision accuracy | 75.00% | 70.00% |
| Answerable question response rate | 68.75% | 62.50% |
| Unsupported question rejection | 100.00% | 100.00% |
| Mean total response time | 1.66 s | 1.81 s |

![RAG approach comparison](results/figures/03_rag_approach_comparison.png)

Although the alternative approaches improved selected
responses, they did not consistently improve the
aggregate evaluation results.

The original pipeline was therefore retained for the
final application.

This decision is based on the available development
evidence and does not establish universal superiority.

### 17.1 Held-out Evaluation

A separate eight-question benchmark was prepared after
the development experiments. It contained six answerable
questions and two unsupported questions.

Reference answers and expected source pages were defined
before execution. The production pipeline and active
knowledge-base version remained unchanged.

| Metric | Development | Held-out |
| --- | ---: | ---: |
| Questions | 20 | 8 |
| Successful executions | 20/20 | 8/8 |
| Execution errors | 0 | 0 |
| Retrieval page recall | 100.00% | 100.00% |
| Citation page recall | 68.75% | 91.67% |
| Abstention decision accuracy | 75.00% | 100.00% |
| Answerable question response rate | 68.75% | 100.00% |
| Unsupported question rejection | 100.00% | 100.00% |
| Mean response time | 1.66 s | 1.53 s |
| Mean factual correctness | 64.58% | 100.00% |
| Mean answer completeness | 67.50% | 100.00% |
| Mean correct fact coverage | 63.33% | 100.00% |
| Fully correct requested facts | 8/16 | 6/6 |

All 13 requested factual fields in the six answerable
held-out questions were assessed as correct. Both
unsupported questions were correctly rejected.

However, H05 contained a citation mismatch. The
90-day Multimedia internship duration is supported by
handbook page 18, while the generated answer cited
page 19. H01 also contained unnecessary wording, and
H04 repeated additional source content.

These observations demonstrate that factual correctness
and citation reliability must be assessed separately.

The higher held-out scores do not establish an improvement
in the model because the two benchmarks contain different
questions and sample sizes. The held-out benchmark uses
the same source documents and is not an unseen-document
evaluation.

The manual assessment was not independently reviewed.
The results should not be interpreted as evidence of
100% general system accuracy.

### Held-out Evaluation Evidence

- [Question dataset](data/evaluation/heldout_questions.json)
- [Evaluation script](evaluate_heldout.py)
- [Evaluation JSON](results/evaluation/heldout_20261129_231203.json)
- [Evaluation CSV](results/evaluation/heldout_20261129_231203.csv)
- [Manual assessment](results/evaluation/heldout_manual_assessment.csv)

To repeat the held-out evaluation:

```powershell
python evaluate_heldout.py
```

## 18. Reproducing the Evaluation

With the original two-document knowledge base active,
run the following commands from the project directory.

```powershell
python evaluate_rag.py
```

The evaluation script generates timestamped JSON and
CSV result files.

The preserved original experiment and comparative
results are available in the evaluation directory.

- [Original evaluation JSON](results/evaluation/evaluation_20261129_222536.json)
- [Original evaluation CSV](results/evaluation/evaluation_20261129_222536.csv)
- [Manual answer assessment](results/evaluation/manual_assessment.csv)
- [Prompt refinement experiment](results/evaluation/improved_prompt_trial.json)
- [Structured-output experiment](results/evaluation/structured_output_trial_20261129_223339.json)

To regenerate the figures from the preserved results:

```powershell
python generate_figures.py
```

New evaluation runs may produce different answers
and response times.

The visualisation script uses the preserved experimental
files rather than automatically replacing the original
benchmark with the latest execution.

## 19. Limitations and Responsible Use

The following limitations were identified:

- Relevant retrieval does not guarantee correct generation.
- Generated answers may omit or misrepresent requested facts.
- Citation validation does not establish semantic faithfulness.
- Strict validation can cause incorrect abstentions.
- The evaluation dataset is small and was reused during development.
- Manual scoring was not independently reviewed.
- Query decomposition may unnecessarily split short question prefixes, introducing irrelevant retrieval queries.
- Image-only PDF content is not processed using OCR.
- University information may become outdated.
- Uploaded documents may contain misleading content or instructions.
- Local result logs are not encrypted.
- Retained index versions may contain removed documents.
- The document-update locking mechanism is Windows-specific.
- Response latency varies with hardware and model availability.
- Production authentication and access controls are not implemented.

Important academic, financial or admissions information
should be verified using authoritative university sources.

## 20. Troubleshooting

| Issue | Suggested Action |
| --- | --- |
| Ollama connection error | Confirm that the local Ollama service is running |
| Model not found | Run ollama list and download the required model |
| No searchable documents | Check PDF filenames, directory and text availability |
| Vector index missing | Build the initial index before launching |
| Embedding dimension mismatch | Rebuild the index using the configured embedding model |
| Upload rejected | Check file size, filename, PDF validity and duplicate content |
| Knowledge base busy | Wait for the current update to finish |
| Notebook import error | Select the rag_env Python interpreter |
| Streamlit command not found | Use python -m streamlit |
| Incomplete or unsupported answer | Review the retrieved evidence and source documents |

## 21. Supporting Documentation and Evidence

- [Executed Jupyter Notebook](notebooks/Lab05_RAG_Pipeline.ipynb)
- [System Architecture](docs/system_architecture.md)
- [Technical Discussion and Evaluation](docs/technical_discussion.md)
- [Individual Reflection and Learning Outcomes](docs/individual_reflection.md)
- [Evaluation Results](results/evaluation/)
- [Evaluation Figures](results/figures/)
- [Practical Screenshots](screenshots/)

The supporting documentation provides additional
implementation details, experimental observations,
limitations and practical learning outcomes.

## 22. Conclusion

UniGuide AI demonstrates the implementation of a
complete local Retrieval-Augmented Generation workflow
using university PDF documents.

The project combines document preparation, local
embeddings, persistent vector storage, semantic retrieval
and language model generation with interactive
application features.

The evaluation highlights an important distinction
between successful information retrieval and reliable
answer generation.

The practical also demonstrates the importance of
reproducibility, transparent reporting of experimental
results and responsible use of document-grounded AI.
