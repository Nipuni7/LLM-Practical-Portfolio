# Lab 06 – AI Agents and Workflow Automation

## Cognivex AI – Intelligent University Assistant

**Module:** PUSL3205 – Large Language Models and Generative AI  
**Student:** P G N Theekshana  
**Student ID:** 10965309  
**Degree:** BSc (Hons) Data Science  

## 1. Overview

This laboratory explores how large language models can be extended beyond text generation through tool calling, persistent memory, retrieval-augmented generation and external service integration.

I developed Cognivex AI progressively, starting with a calculator agent and extending it into a university assistant with document retrieval, conversation memory, calendar management and workflow automation.

The project contains a Python-based agent implementation and an n8n-based automation workflow.

## 2. Learning Objectives

- Implement an LLM-based agent capable of selecting and executing tools.
- Integrate Windows desktop automation and system utilities.
- Store and retrieve conversation history using SQLite.
- Connect an agent to the university knowledge base developed in Lab 05.
- Integrate Google Calendar through OAuth authentication.
- Develop automated workflows using Docker and n8n.
- Apply human approval before selected external actions.
- Evaluate agent behaviour, limitations and security risks.

## 3. Technologies Used

| Technology | Purpose |
|---|---|
| Python 3.11.9 | Agent implementation |
| LangChain | Tool registration and agent interaction |
| Ollama | Local model execution |
| Llama 3.2 3B | Language model and tool selection |
| Qwen3 Embedding 0.6B | Document embeddings |
| PyAutoGUI and PyGetWindow | Windows desktop automation |
| SQLite | Persistent conversation memory |
| ChromaDB | University document retrieval |
| Google Calendar API | Schedule and event management |
| Docker and n8n | Workflow automation |
| Google Sheets | Demonstration student records |
| Google Docs | Document creation and editing |
| Gmail | Email notifications |

## 4. System Architecture

```mermaid
flowchart TD
    U[User] --> P[Python Agents]
    U --> N[n8n Chat Interface]

    P --> L[Local Ollama Model]
    P --> T[Desktop and System Tools]
    P --> M[SQLite Memory]
    P --> R[Lab 05 RAG Pipeline]
    P --> C[Google Calendar]

    N --> A[n8n AI Agent]
    A --> O[Ollama Chat Model]
    A --> S[Simple Memory]
    A --> G[Google Calendar Retrieval]
    A --> SR[Google Sheets Retrieval]
    A --> D[Google Docs]
    A --> H[Human Approval]
    H --> W[Calendar Creation]
    H --> SU[Student Record Update]
    H --> E[Gmail Notification]
```

The Python agents and n8n workflow demonstrate complementary approaches to agent development. The university RAG pipeline and explicit calendar availability checking are implemented in Python.

## 5. Project Structure

```text
Lab-06-AI-Agents/
├── config/          # Local configuration
├── data/            # Runtime data and memory
├── docs/            # Laboratory documentation
├── results/         # Test and verification results
├── screenshots/     # Practical evidence
├── scripts/         # Demonstration and verification scripts
├── src/
│   └── cognivex/
│       ├── agents/
│       ├── calendar/
│       ├── core/
│       ├── integrations/
│       ├── memory/
│       ├── rag/
│       ├── tools/
│       └── ui/
├── tests/           # Functional and regression tests
├── workflows/       # n8n workflow exports
├── requirements.txt
├── .gitignore
└── README.md
```

Private configuration, generated runtime data and virtual environments are excluded from version control. Some local directories may therefore need to be created during setup.

## 6. Installation and Setup

### Prerequisites

- Windows operating system
- Python 3.11
- Ollama
- Docker Desktop for n8n
- Google Cloud configuration for Google service integration
- The prepared Lab 05 university knowledge base for RAG

### Python Environment

Run the following commands from the Lab 06 directory using PowerShell:

```powershell
py -3.11 -m venv agent_env
.\agent_env\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pip check
```

### Local Models

```powershell
ollama pull llama3.2:3b
ollama pull qwen3-embedding:0.6b
ollama list
```

### Python Module Configuration

```powershell
$env:PYTHONPATH = Join-Path (Get-Location).Path "src"
```

Google Calendar integration requires separately configured OAuth credentials and a dedicated test calendar. Private credentials and authentication tokens are not included in this repository.

See the individual laboratory documentation for additional configuration requirements.

### Automated Windows Setup

The [Windows installation script](install_windows.ps1) prepares the Python environment and required local directories.

```powershell
.\install_windows.ps1
```

The script has passed PowerShell syntax validation. A fresh installation using this script has not been independently tested.

### Agent Launch Scripts

| Agent | Launch script |
|---|---|
| Calculator | [Run Calculator Agent](run_part_a_calculator_agent.ps1) |
| Multiple Tools | [Run Multi-tool Agent](run_part_a_multiple_tools_agent.ps1) |
| Persistent Memory | [Run Memory Agent](run_part_b_memory_agent.ps1) |
| RAG | [Run RAG Agent](run_part_c_rag_agent.ps1) |
| Google Calendar | [Run Calendar Agent](run_part_d_google_calendar.ps1) |

Run the relevant script from the Lab 06 directory.

All five launch scripts passed PowerShell syntax validation.

### Calendar Configuration

Copy the [example configuration](config/calendar_config.example.json) to `config/private/calendar_config.json` and replace the placeholder calendar identifier with the dedicated test calendar ID.

Google OAuth credentials and authentication tokens must remain in the private configuration directory.


## 7. Laboratory Activities

### Part A – Calculator and Multi-tool Agents

The calculator agent uses the local language model to interpret arithmetic requests and interact with Windows Calculator. The implementation also reads the displayed result instead of relying entirely on a generated answer.

The multi-tool agent extends this approach with date and time retrieval, Notepad automation, file searching, text file creation and system information.

Execution:

```powershell
python -m cognivex.agents.calculator_agent
python -m cognivex.agents.multi_tool_agent
```

Documentation:

- [Calculator Agent](docs/part_a_calculator.md)
- [Multi-tool Agent](docs/part_a_multi_tool_agent.md)

Evidence:

- [Calculator interaction](screenshots/part_a_calculator_interactive.png)
- [Notepad automation](screenshots/part_a_multitool_notepad.png)
- [File search](screenshots/part_a_multitool_file_search.png)
- [System information](screenshots/part_a_multitool_system_info.png)

### Part B – Persistent Memory Agent

SQLite is used to store conversation interactions and retrieve relevant information during later requests.

I compared independent model requests with memory-enabled interactions and tested whether information could be recalled across separate application sessions.

Additional tests examined missing information, unsuccessful tool execution and the storage of recalled responses.

Execution:

```powershell
python -m cognivex.agents.memory_agent
```

Documentation: [Memory Agent](docs/part_b_memory_agent.md)

Evidence:

- [Without memory](screenshots/part_b_01_without_memory.png)
- [With memory](screenshots/part_b_02_with_memory.png)
- [Persistent memory](screenshots/part_b_04_persistent_memory.png)
- [Storage protection](screenshots/part_b_06_storage_protection.png)

### Part C – Retrieval-Augmented Generation Agent

The RAG agent connects to the university knowledge base developed in Lab 05. Retrieved document content and source metadata provide evidence for university-related responses.

The implementation includes source references and abstention behaviour when sufficient evidence is unavailable.

Execution:

```powershell
python -m cognivex.agents.rag_agent
```

The Lab 05 knowledge base must be prepared before running university document queries.

Documentation: [RAG Agent](docs/part_c_rag_agent.md)

Evidence:

- [Academic information retrieval](screenshots/part_c_01_academic_rag.png)
- [Student club information](screenshots/part_c_02_student_clubs.png)
- [Safe abstention](screenshots/part_c_04_safe_abstention.png)

### Part D – Google Calendar Agent

Google Calendar integration supports schedule retrieval, availability checking and event creation.

A dedicated demonstration calendar was used to avoid modifying personal calendar events during testing. Event creation requires explicit approval, and conflicting time intervals are rejected by the Python implementation.

Execution:

```powershell
python -m cognivex.agents.calendar_agent
```

The `/create-event` command starts the interactive event approval workflow.

Documentation: [Google Calendar Agent](docs/part_d_calendar_agent.md)

Evidence:

- [Calendar access](screenshots/part_d_01_calendar_access.png)
- [Schedule and availability](screenshots/part_d_02_schedule_availability.png)
- [Approval rejection](screenshots/part_d_03_approval_rejection.png)
- [Event creation](screenshots/part_d_04_event_creation.png)
- [Conflict protection](screenshots/part_d_05_conflict_protection.png)

### Part E – n8n Workflow Automation

The n8n implementation uses a chat interface, an AI agent, a local Ollama model and simple conversation memory.

Google Workspace tools extend the workflow with calendar operations, student record management, document creation and email notifications.

Human approval nodes are connected to calendar creation, student record updates and email sending.

Documentation: [n8n Automation](docs/part_e_n8n_automation.md)

Evidence:

- [Memory recall](screenshots/part_e_02_memory_recall.png)
- [Approved calendar creation](screenshots/part_e_04_approved_creation.png)
- [Rejected calendar action](screenshots/part_e_05_rejection.png)
- [Calendar verification](screenshots/part_e_06_calendar_verification.png)
- [Student records retrieval](screenshots/part_e_09_student_records_read.png)

Additional practical evidence:

- [Student record update execution](screenshots/part_e_13_student_update_execution.png)
- [Google Docs creation](screenshots/part_e_14_document_creation.png)
- [Google Docs update](screenshots/part_e_16_document_update_success.png)
- [Generated student report](screenshots/part_e_17_generated_report.png)
- [Email approval](screenshots/part_e_18_email_approval.png)
- [Received email notification](screenshots/part_e_19_email_received.png)
- [Final university assistant workflow](screenshots/part_e_20_final_workflow.png)

Workflow: [Final n8n workflow](workflows/cognivex_university_assistant_final.json)

The exported workflow has been sanitised and is inactive by default. Credentials and resource selections must be configured before execution. The sanitised export has not yet been independently import-tested.

## 8. Final Exercise – Intelligent University Assistant

See the [Final Exercise and Proposed Extensions](docs/final_exercise.md) for implementation details, evaluation and further reading.

| Requirement | Implementation and evaluation |
|---|---|
| Chat interface | n8n chat interface demonstrated |
| AI agent | Local Ollama model and tool selection demonstrated |
| University information retrieval | Python RAG implementation tested |
| Calendar availability | Python availability checking tested |
| Approved event creation | Python and n8n approval workflows demonstrated |
| Student records | Google Sheets retrieval and update operations demonstrated |
| Document generation | Google Docs creation and text insertion demonstrated |
| Email notifications | Approved Gmail sending and receipt demonstrated |

The final n8n workflow contains 14 nodes. The Python and n8n components were evaluated through separate demonstrations rather than a single fully integrated end-to-end test.

## 9. Testing and Evaluation

The project includes functional tests, regression tests, live service verification and recorded practical evidence.

The verification process examined:

- Python dependency compatibility.
- Local model connectivity and tool calling.
- Calculator operations and invalid inputs.
- Desktop automation and generated file contents.
- Persistent memory and information retrieval.
- RAG source references and insufficient evidence handling.
- Calendar availability, approval and conflict protection.
- Google Workspace workflow execution.
- Workflow export privacy checks.

The `tests/`, `scripts/` and `results/` directories contain the supporting verification materials.

The final workflow export passed nine selected privacy checks, including node preservation, connection preservation, credential reference removal and inactive workflow status. These checks do not constitute a complete security assessment.

## 10. Security and Responsible Use

The project uses local model execution where possible and excludes OAuth credentials, authentication tokens, private configuration and conversation databases from version control.

External actions are tested using demonstration data and a dedicated calendar. Human approval provides an additional control before selected operations that modify external services.

Local model execution does not guarantee complete privacy when external Google services are used. Approval controls, restricted permissions and careful handling of retrieved information remain important.

## 11. Limitations

- The local language model occasionally selects an inappropriate tool or produces unsupported responses.
- Windows desktop automation depends on application focus and the current desktop state.
- Memory retrieval uses keyword-based matching and may miss relevant paraphrases.
- RAG responses depend on the coverage and quality of the indexed university documents.
- Retrieved source references do not independently guarantee claim-level correctness.
- The final n8n workflow does not directly integrate the Python RAG pipeline or its explicit calendar conflict-checking logic.
- Google Docs creation and text insertion were demonstrated separately from automatic report generation using student records.
- Gmail sending was demonstrated, but rejection behaviour was not independently verified.
- The sanitised workflow requires local configuration and further import testing.

## 12. Reflection

This laboratory helped me understand that an AI agent is more than a language model connected to several tools. Reliable agent behaviour also depends on input validation, tool selection, error handling, evidence retrieval and appropriate control over external actions.

Testing the individual components exposed practical limitations that were not apparent during initial implementation. In particular, persistent memory, document grounding and approval workflows required additional safeguards to reduce incorrect responses and unintended actions.

The project demonstrates how Python-based agents and low-code workflow automation can support university-related tasks while highlighting the importance of verification before real-world deployment.

## 13. References and Technical Resources

- [LangChain Documentation](https://docs.langchain.com/)
- [Ollama Documentation](https://docs.ollama.com/)
- [Python SQLite Documentation](https://docs.python.org/3/library/sqlite3.html)
- [Chroma Documentation](https://docs.trychroma.com/)
- [Google Calendar API](https://developers.google.com/workspace/calendar/api)
- [Google Sheets API](https://developers.google.com/workspace/sheets/api)
- [Google Docs API](https://developers.google.com/workspace/docs/api)
- [Gmail API](https://developers.google.com/workspace/gmail/api)
- [n8n Documentation](https://docs.n8n.io/)
- PUSL3205 Laboratory Sheet 06.

