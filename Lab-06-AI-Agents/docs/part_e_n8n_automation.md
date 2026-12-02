# Part E – AI Agent Automation with n8n

## 1. Overview

This practical activity extends Cognivex AI into a visual
automation workflow using n8n, Docker, Ollama and Google
Calendar. The workflow provides a conversational interface,
session-based memory and human-reviewed calendar actions.

## 2. Environment

| Component | Configuration |
|---|---|
| Docker | 29.9.3 |
| n8n | 2.47.7 |
| Local model | llama3.2:3b |
| Persistent volume | n8n_data |
| Port | 5678 |
| Timezone | Asia/Colombo |
| Calendar | Dedicated Lab 06 test calendar |

## 3. Workflow Architecture

The exported workflow contains seven nodes:

- Chat Trigger
- AI Agent
- Ollama Chat Model
- Simple Memory
- Google Calendar Get Many Events
- Google Calendar Create Event
- Human Review

The calendar creation tool is protected by a human review
step, while calendar retrieval is available as a read-only
operation.

## 4. Functional Evaluation

| Test | Result |
|---|---|
| Agent introduction | Pass |
| Personal information input | Pass |
| Same-session memory recall | Pass |
| Unknown personal information | Pass |
| Direct calendar retrieval | Pass |
| Agent-based calendar retrieval | Pass after correction |
| Human approval | Pass |
| Approved calendar creation | Pass |
| Human rejection | Pass |
| Calendar state verification | Pass |

The initial agent-based calendar retrieval test returned
an incorrect statement about calendar access despite
successful tool execution. Additional grounding instructions
were introduced, followed by a successful retest.

The approved test event was created on 2 December 2026
from 14:00 to 15:00. The rejected event request for
16:00 to 17:00 did not create an event.

## 5. Human Review and Responsible Automation

The workflow pauses before calendar creation and presents
Approve and Decline options. Both approval and rejection
behaviour were tested against the dedicated test calendar.

This provides a stronger control than relying only on
natural-language confirmation instructions.

## 6. Evidence

- [Agent introduction](../screenshots/part_e_03_agent_introduction.png)
- [Memory recall](../screenshots/part_e_02_memory_recall.png)
- [Unknown information handling](../screenshots/part_e_01_unknown_information.png)
- [Calendar retrieval](../screenshots/part_e_calendar_retrieval.png)
- [Agent calendar retrieval](../screenshots/part_e_calendar_agent_verified.png)
- [Sanitized workflow JSON](../workflows/cognivex_university_assistant.json)

- [Approved event creation](../screenshots/part_e_04_approved_creation.png)
- [Human rejection result](../screenshots/part_e_05_rejection.png)
- [Final calendar verification](../screenshots/part_e_06_calendar_verification.png)

## 7. Reproducibility and Privacy

The original workflow export is retained privately.
The portfolio copy preserves all seven nodes and their
connections while removing three credential references
and two private calendar selectors.

The sanitized workflow passed eight automated privacy
checks. Credentials and calendar selections must be
configured again after importing the workflow.

The workflow is exported in an inactive state.

## 8. Limitations

- Simple Memory was evaluated within a chat session,
  not across application restarts.
- Tool selection can vary between model responses.
- Calendar grounding required prompt refinement.
- The human review message did not reliably display
  the proposed event parameters.
- Approval and rejection were verified for selected
  scenarios rather than every possible calendar request.
- Automated privacy checks do not replace manual review.

## 9. Learning Outcomes

This activity demonstrates how a local language model
can be connected to external services through a visual
automation platform. It also illustrates the importance
of tool grounding, human oversight, functional testing
and credential protection in agent-based applications.

The implementation shows that successful workflow
execution alone does not guarantee a correct response.
Tool outputs and external application states must also
be verified.
