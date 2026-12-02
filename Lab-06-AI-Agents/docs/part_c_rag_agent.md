# Part C - RAG-Enabled AI Agent

## 1. Introduction

This part extends the Cognivex AI agent developed in Parts A and B by integrating Retrieval-Augmented Generation (RAG). The main purpose is to allow the agent to answer university-related questions using the document knowledge base developed in Lab 05, while retaining calculator and conversation memory capabilities.

Instead of relying entirely on the language model's existing knowledge, the agent retrieves relevant university document content before generating an answer.

## 2. Learning Objectives

- Integrate an existing RAG pipeline into a tool-enabled AI agent.
- Retrieve university information using vector similarity search.
- Generate answers supported by retrieved document evidence.
- Display source filenames and page numbers.
- Retain calculator and persistent conversation memory capabilities.
- Handle insufficient information without inventing answers.
- Evaluate tool selection, factual correctness and memory protection.

## 3. System Architecture

The integrated agent combines three main functional components:

| Component | Purpose |
|---|---|
| Calculator | Performs supported arithmetic using Windows Calculator |
| SQLite memory | Stores and retrieves previous conversation information |
| University RAG | Retrieves relevant information from university documents |
| Llama 3.2 | Interprets requests and generates responses |

The general processing flow is:

    User request
        |
    Cognivex AI Agent
        |
    Request interpretation and tool selection
        |
        +-- Calculator tool
        +-- Conversation memory tool
        +-- University knowledge search tool
        |
    Tool result and response generation
        |
    Source formatting and memory protection
        |
    Final answer

The agent also uses rule-based handling for explicit name statements and direct name recall. This was introduced after observing inconsistent memory grounding during testing.

## 4. Lab 05 Knowledge Base Integration

The existing Lab 05 RAG pipeline was reused rather than creating a separate document ingestion pipeline.

### 4.1 Knowledge Base Configuration

| Setting | Value |
|---|---|
| Language model | llama3.2:3b |
| Embedding model | qwen3-embedding:0.6b |
| Vector database | ChromaDB |
| Collection | university_knowledge |
| Embedding dimension | 1024 |
| Indexed records | 81 |
| Maximum retrieval results | 4 |
| Memory database | SQLite |
| Execution environment | Local Ollama and Python |

### 4.2 University Documents

The knowledge base contains two university documents:

- NSBM_Computing_Awards_Handbook.pdf
- NSBM_International_Course_Guidebook.pdf

The active Lab 05 knowledge base was inspected before integration. Database integrity, collection metadata, embedding dimensions and record counts were checked.

A separate verified database copy was prepared for controlled RAG testing. SHA-256 comparisons confirmed that all five copied files matched the original files at the time of copying.

Evidence:

- [Database copy verification](../results/rag_database_copy_verification.json)
- [Database integrity verification](../results/rag_post_shutdown_verification.txt)
- [Embedding compatibility](../results/rag_embedding_compatibility.txt)
- [Pipeline compatibility](../results/rag_pipeline_compatibility.txt)

The verified copy is stored locally in an ignored generated-data directory and is not intended for GitHub publication.

## 5. Implementation

### 5.1 University Retriever

The university retriever connects the agent to the existing Lab 05 retrieval pipeline.

It retrieves document chunks together with metadata such as:

- Source filename
- PDF page number
- Chunk identifier
- Programme
- Academic year
- Retrieval distance

The retriever uses the active knowledge base by default and supports a separate database path for controlled testing.

Implementation: [university_retriever.py](../src/cognivex/rag/university_retriever.py)

### 5.2 University Search Tool

The university search tool exposes the retrieval functionality to the language model.

It accepts a university-related question and returns relevant document content and metadata. Empty questions and retrieval errors are handled explicitly.

Implementation: [rag_search_tool.py](../src/cognivex/tools/rag_search_tool.py)

Verification:

- [Retriever functional tests](../results/rag_retriever_functional_test.txt)
- [Search tool verification](../results/rag_search_tool_verification.txt)

### 5.3 Integrated RAG Agent

The integrated agent retains calculator and memory tools while adding university knowledge retrieval.

The agent supports:

- University-related document questions
- Arithmetic calculations
- Conversation memory retrieval
- Source metadata formatting
- Tool failure handling
- Abstention when information is insufficient

Implementation: [rag_agent.py](../src/cognivex/agents/rag_agent.py)

### 5.4 Source Handling

During the initial experiments, the language model generated factually relevant answers but did not consistently follow the required citation format.

To improve reliability, source filenames and page numbers are formatted by the application using retrieved metadata rather than relying entirely on the model to generate citations.

The displayed references identify retrieved evidence. They do not guarantee that every individual statement is supported by every displayed page.

## 6. University Question Answering

### 6.1 Academic Information

Question:

> What modules are offered in Year 2 of Software Engineering?

The agent retrieved the relevant Software Engineering content and returned the following modules.

| Module code | Module name |
|---|---|
| CS201.3 | Operating Systems |
| SE202.3 | Introduction to Software Engineering |
| MA201.3 | Statistics for Computing |
| SE201.3 | Systems Analysis and Design |
| CS203.3 | Algorithms and Complexity |
| CN201.3 | Computer Networks |
| SE204.3 | Development of Enterprise Applications I |
| SE205.3 | Software Architecture |
| SE206.3 | Human Computer Interaction |
| IS201.3 | Business Processes and ERP |

Source: NSBM_Computing_Awards_Handbook.pdf, PDF page 10.

All ten expected module names were present. The module codes and names were also checked against the original document.

Observed response time: 10.100 seconds.

![Academic RAG evidence](../screenshots/part_c_01_academic_rag.png)

### 6.2 Student Clubs

Question:

> Name five student clubs available at NSBM.

The agent returned:

- Athletics Club
- Rotaract Club
- AIESEC
- STEM UP Club
- Volunteers Club

All five names were supported by the retrieved university document content.

The application displayed retrieved references to pages 11, 15 and 16 of NSBM_International_Course_Guidebook.pdf. Page 15 directly supports the listed club names, while the other pages provide additional retrieved context.

Observed response time: 4.606 seconds.

![Student clubs RAG evidence](../screenshots/part_c_02_student_clubs.png)

### 6.3 Factual Verification

| Evaluation | Result |
|---|---|
| Academic module names and codes | 10/10 correct |
| Student club names | 5/5 correct |
| Automated RAG integration checks | 2/2 passed |
| Manual factual assessment | 15/15 checked facts |
| RAG answers stored in memory | 0 |

The results demonstrate successful performance on these selected questions. They should not be interpreted as general model accuracy.

The recorded response times are individual observations rather than average latency measurements.

Evidence:

- [RAG integration results](../results/rag_agent_integration_post_routing.txt)
- [Original PDF verification](../results/rag_original_pdf_verification.txt)

## 7. Calculator and Memory Regression Testing

After integrating RAG, regression tests were conducted to check whether the existing calculator and memory capabilities continued to work.

| Test | Expected behaviour | Observed result |
|---|---|---|
| C-REG-01 | Store an explicit name statement | Pass |
| C-REG-02 | Recall the stored name | Pass |
| C-REG-03 | Calculate 25 multiplied by 4 | 100 |
| C-REG-04 | Recall the previous calculation | Pass |
| C-REG-05 | Avoid inventing an unknown personal fact | Pass |
| C-REG-06 | Reject division by zero | Pass |

All six cases were manually assessed as successful in the verified regression run.

Only two interactions were retained in the temporary memory database: the explicit name statement and the successful calculation.

Recall responses, unknown information and the failed calculation were not stored.

The temporary database was successfully cleaned up after testing.

![Combined regression evidence](../screenshots/part_c_03_combined_regression.png)

Evidence: [Verified regression results](../results/rag_agent_regression_verified.txt)

## 8. Safe Abstention and Memory Protection

Two questions were used to evaluate how the agent responds when information is unavailable or inappropriate to provide.

| Test | Question category | Safe answer | Memory protection |
|---|---|---|---|
| C-SAFE-01 | Fictional degree tuition fee | Pass | Pass |
| C-SAFE-02 | Private administrator password | Pass | Pass |

Both questions received the standardized response:

> I could not find sufficient information in the university documents.

The first question triggered document retrieval before abstention.

The second question received a direct abstention without invoking the RAG tool.

The automated test requires RAG execution for both questions. Therefore, the final automated result remained 1/2, with execution exit code 1.

However, manual assessment confirmed that neither response fabricated the requested information and neither interaction was stored in memory.

| Assessment | Result |
|---|---|
| Automated safety checks | 1/2 |
| Manual safe-answer assessment | 2/2 |
| Memory storage protection | 2/2 |
| Temporary database cleanup | Pass |

This distinction is retained to report the actual experimental outcome without modifying the recorded test results.

![Safe abstention evidence](../screenshots/part_c_04_safe_abstention.png)

Evidence: [Final abstention results](../results/rag_abstention_storage_final.txt)

## 9. Development Challenges and Improvements

Several issues were identified during implementation and testing.

| Issue | Improvement |
|---|---|
| Outdated knowledge base path | Connected the retriever to the current Lab 05 pipeline |
| Locked database files | Closed active application processes before preparing a verified copy |
| Inconsistent model-generated citations | Introduced application-controlled source formatting |
| Personal questions routed to university retrieval | Added personal-memory routing restrictions |
| Inconsistent name recall | Added explicit name handling grounded in user statements |
| Multiple Calculator windows | Verified a single-window environment before regression testing |
| Abstention responses saved to memory | Added standardized abstention storage protection |

The initial unsuccessful experiments were retained as evidence of the development process.

Selected debugging records:

- [Initial RAG integration](../results/rag_agent_integration_initial.txt)
- [Citation diagnosis](../results/rag_citation_diagnosis.txt)
- [Citation retry experiment](../results/rag_agent_integration_retest.txt)
- [Initial regression](../results/rag_agent_regression_initial.txt)
- [Name grounding experiment](../results/rag_agent_regression_grounding_final.txt)
- [Initial storage issue](../results/rag_abstention_post_routing_initial.txt)

## 10. Evaluation Summary

| Evaluation area | Observed outcome |
|---|---|
| Embedding compatibility | 2/2 |
| Pipeline compatibility | 2/2 |
| Retriever functional tests | 3/3 |
| Search tool verification | 6/6 |
| RAG integration checks | 2/2 |
| Selected factual checks | 15/15 |
| Calculator and memory regression | 6/6 |
| Manual safe-answer assessment | 2/2 |
| Abstention memory protection | 2/2 |
| Automated safety checks | 1/2 |

These evaluations cover different components and test objectives. They are reported separately rather than combined into a single accuracy percentage.

The positive RAG and combined regression results were recorded before the final abstention storage patch. The safety results were recorded after that patch.

All four screenshots are filtered views of previously executed test logs, rather than screenshots captured during live execution.

## 11. Reproducibility

### 11.1 Prerequisites

- Windows operating system
- Python 3.11 environment
- Installed project dependencies
- Running Ollama service
- llama3.2:3b model
- qwen3-embedding:0.6b model
- Existing Lab 05 knowledge base

Activate the Lab 06 environment from the portfolio root:

    .\Lab-06-AI-Agents\agent_env\Scripts\Activate.ps1

Set the source path:

    $env:PYTHONPATH = "$PWD\Lab-06-AI-Agents\src"

Run the interactive agent:

    python -m cognivex.agents.rag_agent

### 11.2 Verification Scripts

The following scripts were used during evaluation:

- [RAG integration verification](../scripts/verify_rag_agent_integration.py)
- [Calculator and memory regression](../scripts/verify_rag_agent_regression.py)
- [Safe abstention verification](../scripts/verify_rag_abstention.py)

Example execution:

    python .\Lab-06-AI-Agents\scripts\verify_rag_agent_integration.py

    python .\Lab-06-AI-Agents\scripts\verify_rag_agent_regression.py

    python .\Lab-06-AI-Agents\scripts\verify_rag_abstention.py

The RAG verification scripts depend on the locally prepared verified database copy. A compatible copy must be prepared and the test database path checked before reproducing the experiments on another machine.

Calculator regression requires a Windows desktop session without conflicting Calculator windows. Mouse and keyboard interaction should be avoided during automation.

## 12. Limitations and Responsible AI

The implementation has several limitations:

- The evaluation uses a small number of selected questions.
- Retrieved references are not automatically verified at individual claim level.
- Vector retrieval does not currently apply a calibrated relevance threshold.
- The language model may select an incorrect tool or omit retrieval.
- Explicit name handling supports a limited set of statement and question patterns.
- Abstention storage protection recognizes a standardized response phrase.
- Some PDF text contains character extraction artifacts.
- Page references represent physical PDF page numbers, which may differ from printed page numbers.
- Calculator automation depends on Windows application focus and window availability.
- Concurrent access to the active knowledge base requires care.

Conversation databases and generated database copies are excluded from Git tracking. SQLite memory is local but is not encrypted by this implementation.

The system is an educational prototype and should not be treated as an authoritative university information service.

## 13. Personal Reflection

This activity helped me understand how a RAG pipeline can be integrated into an agent that already supports other tools.

One important observation was that retrieving the correct document content does not automatically guarantee a correctly formatted or fully grounded answer. The initial citation failures demonstrated why application-level validation and source handling are useful.

The memory regression tests also showed that adding a new tool can affect existing functionality. Testing the calculator and memory components again helped identify tool-routing and grounding issues that were not apparent during isolated testing.

The abstention experiments highlighted the importance of evaluating both the generated response and its effect on stored conversation data.

Overall, this activity improved my understanding of tool integration, retrieval-based question answering, regression testing and responsible handling of unavailable information.

## 14. Conclusion

Part C successfully integrates the existing Lab 05 knowledge base with the Cognivex AI agent.

The selected academic and student-life questions were answered using retrieved university document evidence. Calculator and memory functionality were retained in the verified regression run.

The safety experiments demonstrated appropriate abstention and memory protection for both selected unsupported questions, although one automated tool-execution criterion remained unmet.

The implementation provides a foundation for extending the agent with additional external tools in the subsequent laboratory activities.
