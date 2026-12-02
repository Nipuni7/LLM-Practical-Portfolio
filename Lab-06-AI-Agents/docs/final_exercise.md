# Final Exercise – Intelligent University Assistant

## 1. Introduction

The final exercise extends Cognivex AI into a university assistant that combines local language model execution, tool calling, persistent memory, document retrieval and Google Workspace automation.

The implementation consists of Python agents and a complementary n8n workflow.

## 2. Functional Requirements

| Requirement | Implementation | Evaluation |
|---|---|---|
| Chat interface | n8n Chat Trigger | Demonstrated |
| Intelligent agent | Llama 3.2 3B and tool calling | Demonstrated |
| University information | Lab 05 RAG integration in Python | Tested |
| Calendar availability | Python Calendar API integration | Tested |
| Approved event creation | Python and n8n approval workflows | Demonstrated |
| Student records | Google Sheets retrieval and update | Demonstrated |
| Document generation | Google Docs creation and text insertion | Demonstrated separately |
| Email notifications | Gmail with human approval | Sending and receipt verified |

## 3. Google Workspace Integration

### Google Calendar

The calendar integration supports schedule retrieval and event creation. A dedicated test calendar was used for the demonstrations.

The Python implementation checks availability and rejects conflicting event requests. The n8n workflow uses human approval before executing the calendar creation tool.

Both approval and rejection behaviour were demonstrated.

### Google Sheets

Google Sheets was used to demonstrate student record management using synthetic student data.

The workflow includes separate tools for retrieving records and updating a selected record. Human approval is required before the update tool executes.

The update demonstration targeted student ST003 and requested a status change to Active.

### Google Docs

Separate Google Docs tools were configured for document creation and text insertion.

A demonstration student status report was created and populated with supplied text. This verified the document operations, but did not establish a complete automated reporting pipeline from Google Sheets.

### Gmail

The Gmail integration demonstrated notification delivery through a human-approved sending operation.

A test notification was sent to the configured recipient, and its receipt was verified in the inbox.

Email rejection behaviour was not independently tested.

## 4. Human Approval and Safety

Human approval nodes were connected to calendar creation, student record updates and email sending.

The approval mechanism provides an additional control over external actions. However, it does not independently guarantee that the selected tool or its parameters are correct.

During testing, a document-related request was incorrectly routed to a calendar tool. This illustrates the importance of reviewing both the selected operation and its parameters before approval.

The Python implementation includes additional input validation, error handling and calendar conflict protection.

## 5. Workflow Export

The final n8n workflow contains 14 nodes.

[Sanitised workflow export](../workflows/cognivex_university_assistant_final.json)

The exported workflow passed nine selected privacy checks:

- All 14 nodes preserved.
- Workflow connections preserved.
- Credential references removed.
- No email addresses detected by the audit.
- No OAuth secret patterns detected.
- No private Google URL patterns detected.
- Workflow inactive.
- Pinned data empty.
- Original private backup unchanged.

These checks are limited to the inspected fields and patterns. Local credentials and resource identifiers must be configured before using the exported workflow.

The sanitised export has not been independently import-tested.

## 6. Further Reading and Proposed Extensions

The following extensions are proposed designs rather than completed implementations.

### 6.1 Weather Notification Agent

A scheduled workflow could retrieve weather information from a weather API and send notifications when predefined conditions are met.

The design would include location configuration, threshold validation and duplicate notification prevention.

### 6.2 GitHub Activity Monitoring Agent

An agent could retrieve repository activity through the GitHub API and summarise recent commits, issues and pull requests.

Read-only permissions and scheduled summaries would reduce unnecessary access and repeated manual checking.

### 6.3 Currency Exchange Monitoring Agent

A workflow could retrieve exchange rates from a reliable financial data provider and notify users when a configured threshold is reached.

The notification should include the data source, currency pair and retrieval timestamp.

### 6.4 Multi-agent University Assistant

Specialised agents could handle academic information, student records, scheduling and communication.

A coordinating agent could route requests to the appropriate specialist while maintaining separate permissions and approval requirements.

### 6.5 Automated Research Monitoring

A scheduled research workflow could retrieve publications from academic sources, identify relevant papers and generate referenced summaries.

Duplicate detection, publication metadata verification and human review would help maintain the reliability of the summaries.

## 7. Evaluation and Limitations

The individual components demonstrate the main capabilities required for an intelligent university assistant.

However, the Python RAG pipeline and explicit calendar availability checking are not directly connected to the final n8n workflow.

The Google Workspace operations were demonstrated separately rather than through one complete end-to-end university administration task.

Further testing is required to improve tool selection, approval message clarity, resource validation and workflow reproducibility.

## 8. Supporting Documentation

- [Calculator Agent](part_a_calculator.md)
- [Multi-tool Agent](part_a_multi_tool_agent.md)
- [Memory Agent](part_b_memory_agent.md)
- [RAG Agent](part_c_rag_agent.md)
- [Google Calendar Agent](part_d_calendar_agent.md)
- [n8n Automation](part_e_n8n_automation.md)
- [Main Laboratory README](../README.md)
