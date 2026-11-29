# Individual Reflection and Learning Outcomes

## 1. Understanding Retrieval-Augmented Generation

Through this practical, I developed a better understanding
of how Retrieval-Augmented Generation combines information
retrieval with language model generation.

I learned that a language model does not need to be
retrained whenever new reference documents are introduced.
Instead, relevant information can be retrieved from an
external knowledge base and supplied as context during
answer generation.

## 2. Practical Skills Developed

During the implementation of UniGuide AI, I gained
practical experience in:

- Configuring a local LLM environment using Ollama.
- Extracting and preprocessing information from PDFs.
- Applying document chunking and metadata management.
- Generating embeddings using Qwen3.
- Building and accessing a persistent ChromaDB index.
- Implementing semantic retrieval and answer generation.
- Developing command-line and Streamlit interfaces.
- Managing multiple documents and dynamic PDF uploads.
- Evaluating generated answers and source references.
- Maintaining reproducible experimental evidence.

## 3. Challenges and Problem-Solving

### 3.1 Document Preparation

One challenge was extracting meaningful information from
university documents containing academic tables and
multi-column layouts.

The initial extraction did not always preserve the
intended reading order. I addressed this by improving
the preprocessing strategy and retaining programme,
academic-year and page metadata.

This helped me understand that document quality and
preprocessing decisions directly influence retrieval.

### 3.2 Multiple-Document Retrieval

When questions required information from different
documents, applying a single metadata filter could
restrict retrieval unnecessarily.

Query decomposition was introduced to retrieve evidence
for suitable subquestions separately.

This demonstrated the importance of adapting retrieval
strategies to the structure of a user's question.

### 3.3 Citation Validation

Another challenge was that the language model sometimes
generated correct information using an unexpected
citation format.

In some cases, the model provided a supported answer
and then added an insufficient-information statement.

These responses were rejected by the validation logic,
resulting in incorrect abstentions.

This helped me recognise the trade-off between strict
response validation and answer coverage.

## 4. Learning from Evaluation

The evaluation was particularly useful because it
revealed differences between retrieval performance
and final answer quality.

The original pipeline achieved 100% retrieval page
recall on the development benchmark. However, only
eight of the 16 answerable questions contained all
requested facts correctly.

This showed that retrieving the expected source pages
does not automatically guarantee accurate generation.

I also investigated prompt refinement and structured
JSON output. Although these approaches improved
selected responses, they did not consistently improve
the overall evaluation results.

The original pipeline was therefore retained based
on the available comparative evidence.

This experience reinforced the importance of evaluating
proposed improvements rather than assuming that a more
complex approach will necessarily perform better.

## 5. Software Development and Reproducibility

The project was organised into separate components
for document ingestion, indexing, retrieval, application
interfaces, logging and evaluation.

Pinned dependencies, configuration templates and
reproducible visualisation scripts were maintained.

The consolidated Jupyter notebook was executed
successfully, with all 15 code cells completed and
no execution errors.

I also learned the importance of preserving original
experimental results and documenting unsuccessful
experiments rather than replacing them with only
favourable outcomes.

## 6. Responsible Use of RAG

This practical highlighted several risks associated
with document-based question-answering systems.

Generated answers may contain incorrect facts even
when relevant documents have been retrieved.

University information may also become outdated,
particularly information concerning fees, admissions
and institutional policies.

Although the application includes citation validation
and insufficient-evidence responses, these mechanisms
do not guarantee factual correctness.

The system should therefore be treated as an
educational prototype, with important information
verified against authoritative university sources.

Local document storage and response logging also
require careful consideration of privacy and data
retention.

## 7. Future Development

If I continued developing this application, I would
prioritise:

- Creating a larger, independently reviewed evaluation dataset containing unseen documents.
- Improving the extraction of academic module tables.
- Investigating claim-level evidence verification.
- Comparing alternative language and embedding models.
- Evaluating different chunk sizes and retrieval limits.
- Improving document retention and privacy controls.

These improvements would help assess whether the
system can become more reliable across a wider range
of university-related questions.

## 8. Learning Outcomes Achieved

| Learning Area | Evidence from the Practical |
| --- | --- |
| RAG architecture | Implemented document ingestion and online question answering |
| Embedding generation | Generated and inspected numerical text embeddings |
| Vector databases | Built and queried persistent ChromaDB indexes |
| Semantic retrieval | Applied similarity retrieval and metadata filtering |
| LLM integration | Generated answers through a local Ollama model |
| Application development | Implemented CLI and Streamlit interfaces |
| Experimental evaluation | Compared original, refined-prompt and structured-output approaches |
| Critical analysis | Identified factual errors, citation limitations and incorrect abstentions |
| Reproducibility | Maintained dependencies, evaluation files and an executed notebook |
| Responsible AI | Considered unsupported answers, document freshness and privacy |

## 9. Overall Reflection

This practical helped me understand RAG as a complete
system rather than simply a method of connecting a
language model to documents.

The most important lesson was that retrieval,
generation and response validation must be evaluated
as separate but interconnected components.

Developing UniGuide AI provided an opportunity to
apply theoretical concepts through implementation,
experimentation and critical analysis.

The experience also established a foundation for
developing and evaluating more reliable
document-grounded AI applications in future projects.
