# Part D - Google Calendar Integration

## 1. Overview

In this activity, I extended Cognivex AI with Google Calendar
integration while retaining the calculator, SQLite memory
and university RAG functionalities developed in Parts A-C.

## 2. Implementation

The application uses the Google Calendar API with OAuth 2.0
authentication. A dedicated test calendar was configured
with the Asia/Colombo timezone.

The implementation supports:

- Retrieving today's calendar schedule.
- Checking availability for a specified time interval.
- Creating events after explicit user approval.
- Rejecting overlapping events.
- Routing calculator, memory, RAG and calendar requests.

Calendar operations and approval decisions are handled
through controlled application logic rather than relying
entirely on language model decisions.

## 3. Authentication and Calendar Access

An initial OAuth refresh error was resolved by obtaining
fresh authorisation. Live API access was subsequently verified.

![Calendar access](../screenshots/part_d_01_calendar_access.png)

[Verification report](../results/calendar_live_access_final.txt)

## 4. Schedule and Availability

Both empty and populated calendar schedules were tested.
The populated schedule test used a simulated local date
with actual Calendar API data.

![Schedule verification](../screenshots/part_d_02_schedule_availability.png)

[Schedule results](../results/calendar_live_schedule_verification.txt)

## 5. Human Approval and Event Creation

The event creation workflow collects event details,
checks availability, displays the proposed event and
requests explicit confirmation before insertion.

A rejected request did not create an event.

![Approval rejection](../screenshots/part_d_03_approval_rejection.png)

An approved synthetic event was successfully created
for 2 December 2026, from 10:00 AM to 11:00 AM.

![Event creation](../screenshots/part_d_04_event_creation.png)

An overlapping request from 10:30 AM to 11:30 AM
was rejected before the approval stage.

![Conflict protection](../screenshots/part_d_05_conflict_protection.png)

[Creation verification](../results/calendar_live_creation_verification.txt)

[Conflict verification](../results/calendar_live_conflict_retest.txt)

## 6. Combined Agent

The combined agent integrates the previous laboratory
functionalities with calendar operations.

![Combined agent](../screenshots/part_d_06_combined_agent.png)

[Routing tests](../results/combined_agent_verification.txt)

## 7. Verification Results

| Verification | Passed |
|---|---:|
| Calendar configuration | 16/16 |
| Calendar operations - mocked | 14/14 |
| Approval workflow - mocked | 15/15 |
| Calendar response formatting | 16/16 |
| Combined agent routing - mocked | 21/21 |
| Combined calendar state - live | 6/6 |
| Calculation recall correction | 7/7 |
| Programme grounding verification | 9/9 |
| Final functional regression | 8/8 |

## 8. Failure Analysis and Corrections

The initial combined regression passed six out of eight
scenarios.

Calculation recall incorrectly triggered calculator tools.
A dedicated memory recall route was introduced to retrieve
previous calculation requests without recalculation.

The academic retrieval test returned modules from unrelated
degree programmes. An audit of 81 indexed chunks confirmed
that the available documents did not provide a verified
Data Science curriculum.

A targeted coverage guard was introduced to prevent
unsupported curriculum answers.

The final regression passed all eight selected scenarios
through manual response assessment.

![Final regression](../screenshots/part_d_07_final_regression.png)

- [Initial regression](../results/combined_agent_regression.txt)
- [Final regression](../results/combined_agent_regression_final.txt)
- [Functional assessment](../results/combined_agent_functional_assessment.csv)

These results represent selected functional scenarios,
not overall language model accuracy.

## 9. Security and Limitations

OAuth credentials, tokens, private calendar configuration
and conversation databases are excluded from Git tracking.

Event creation requires explicit approval and availability
checking. However, concurrent calendar changes may still
introduce conflicts between checking and insertion.

The OAuth scope is broader than the dedicated test calendar.
Application-level configuration restricts calendar operations.

Calculation recall returns the previous recorded request,
rather than independently verifying its numerical result.

The Data Science coverage guard is specific to the current
knowledge base. Retrieved references do not guarantee
claim-level citation accuracy.

## 10. Reproducibility

Run the combined agent from the portfolio root using:

    $lab = (Resolve-Path ".\Lab-06-AI-Agents").Path
    $env:PYTHONPATH = Join-Path $lab "src"
    & "$lab\agent_env\Scripts\python.exe" -m cognivex.agents.calendar_agent

Valid OAuth configuration, internet access, the local Ollama
service and the Lab 05 knowledge base are required.

The screenshots show recorded verification outputs and
selected summaries rather than new live executions.

## 11. Reflection

This activity demonstrated the importance of separating
language model decisions from sensitive external actions.

Testing also showed that successful tool execution does
not necessarily guarantee a correct final answer.
Preserving initial failures and verifying targeted
corrections helped identify and reduce these problems.

Future improvements could include broader routing tests,
more general evidence validation and stronger protection
against concurrent calendar changes.
