# Part B - AI Agent with Persistent Memory

## 1. Introduction

In this part of the laboratory, I extended Cognivex AI by introducing persistent conversation memory using SQLite. The main objective was to investigate how an AI agent can retrieve information from previous interactions instead of processing every request independently.

The implementation uses the local Llama 3.2 3B model through Ollama, LangChain tool integration and SQLite for persistent storage.

## 2. Objectives

- Compare agent behaviour with and without persistent memory.
- Implement local conversation storage and retrieval.
- Develop a conversation memory search tool.
- Verify memory persistence across independent Python processes.
- Integrate persistent memory with the Calculator tool.
- Investigate retrieval and response grounding failures.
- Reduce unnecessary storage of generated recall answers.

## 3. Implementation Structure

| Component | Responsibility |
|---|---|
| [memory_agent.py](../src/cognivex/agents/memory_agent.py) | Agent execution and tool coordination |
| [sqlite_memory.py](../src/cognivex/memory/sqlite_memory.py) | Database initialization, storage and retrieval |
| [memory_search_tool.py](../src/cognivex/tools/memory_search_tool.py) | Conversation memory search |
| [calculator_agent.py](../src/cognivex/agents/calculator_agent.py) | Windows Calculator integration |

The agent registers three tools:

- open_calculator
- calculate_expression
- search_conversation_memory

The model selects tools according to the user request. Successful tool results are returned to the model as evidence for generating its response.

## 4. SQLite Memory Implementation

SQLite was selected because it provides lightweight local storage without requiring a separate database server.

The conversation database is stored at:

    data/memory/cognivex_memory.db

### Database schema

| Column | Data type | Purpose |
|---|---|---|
| id | INTEGER | Unique interaction identifier |
| user_message | TEXT | Original user request |
| assistant_response | TEXT | Generated assistant response |
| created_at | TEXT | Interaction timestamp |

Parameterized SQL queries are used for database operations. Search input and retrieval limits are validated.

Database creation, integrity and table structure were verified successfully.

![SQLite verification](../screenshots/part_b_03_sqlite_verification.png)

[Database verification output](../results/memory_database_verification.txt)

## 5. Without-Memory and With-Memory Comparison

I first tested the model without conversation history or SQLite memory. Each request was processed independently.

The original demonstration used the name Alex. A second baseline used Nipuni to match the with-memory demonstration.

Both matched demonstrations used llama3.2:3b and the same introduction and recall question.

| Interaction | Without memory | With memory |
|---|---|---|
| My name is Nipuni. | Acknowledged the name | Acknowledged and stored the interaction |
| What is my name? | Could not recall the name | Correctly recalled Nipuni |

### 5.1 Without-memory demonstration

![Without memory](../screenshots/part_b_01_without_memory.png)

[Original baseline](../results/memory_without_baseline.txt)

[Matched baseline](../results/memory_without_matched.txt)

### 5.2 With-memory demonstration

![With memory](../screenshots/part_b_02_with_memory.png)

[With-memory execution output](../results/memory_storage_protection_regression.txt)

The comparison demonstrates the benefit of external memory for this particular recall task.

However, the two agents use different instructions and tool configurations. Therefore, this is a practical system comparison rather than a strictly controlled model ablation or comprehensive benchmark.

## 6. Memory Search Tool

The memory search tool retrieves conversation records through SQLite keyword matching.

Each retrieved record contains:

- Memory ID
- Original user message
- Assistant response
- Timestamp

The tool returns a clear no-match response when no matching records are available.

During integration testing, the keyword calculation failed to retrieve a record containing the word calculate.

To address this issue, I introduced controlled keyword expansion for four arithmetic-related variants:

- calculate
- calculation
- calculated
- calculations

Matching records are merged using their memory IDs to prevent duplicate retrieval. The five most recent matching records are returned.

This improvement addresses the observed vocabulary mismatch but does not provide general semantic search.

[Keyword expansion regression](../results/memory_keyword_expansion_regression.txt)

[Existing memory search regression](../results/memory_search_tool_post_expansion.txt)

## 7. Persistence Across Independent Processes

A dedicated test database was used to verify persistence across two independent Python processes.

The first process stored the user introduction and terminated. The second process retrieved the previously stored information.

The agent correctly returned Nipuni after the restart, demonstrating that the information was stored externally rather than retained only in the active Python process.

![Persistent memory](../screenshots/part_b_04_persistent_memory.png)

[First process output](../results/memory_persistence_session_01.txt)

[Second process output](../results/memory_persistence_session_02.txt)

This demonstration was completed before the recall storage protection improvement. Therefore, the earlier output also shows the recall interaction being stored.

## 8. Calculator and Memory Integration

The Calculator tool was integrated with persistent memory to investigate whether the agent could execute a calculation and recall the previous request.

### Final integration results

| Test | Expected behaviour | Observed result |
|---|---|---|
| B-CAL-01 | Calculate 25 multiplied by 4 | Correct tool result: 100 |
| B-CAL-02 | Recall the previous calculation | Correctly recalled 25 multiplied by 4 |
| B-CAL-03 | Handle unavailable personal information | Reported that the information was unavailable |

All three final responses were manually assessed against the expected behaviour and passed.

Only the successful calculation interaction was stored in the isolated test database.

![Calculator and memory](../screenshots/part_b_05_calculator_memory.png)

[Initial integration output](../results/calculator_memory_integration_initial.txt)

[Final integration output](../results/calculator_memory_integration_final.txt)

## 9. Problems Identified and Improvements

### 9.1 SQLite connection management

The initial database tests passed their functional checks, but temporary database cleanup failed because a SQLite connection remained open on Windows.

I updated the connection management using contextlib.closing while preserving the existing transaction commits.

The subsequent functional tests and temporary database cleanup completed successfully.

[Initial database test output](../results/memory_functional_initial.txt)

[Corrected database test output](../results/memory_functional_verification.txt)

### 9.2 Incorrect interpretation of retrieved memory

During the initial name recall demonstration, the memory search tool retrieved the correct name, but the model incorrectly reported that no matching information existed.

I revised the agent instructions and the presentation of retrieved evidence to encourage responses grounded in original user statements.

The subsequent name recall test returned the correct name.

[Initial recall failure](../results/memory_recall_initial_failure.txt)

[Grounding retest](../results/memory_grounding_retest.txt)

### 9.3 Unsupported success after tool failure

The initial Calculator integration encountered multiple Calculator windows. Although the tool returned an error, the model generated a successful calculation response.

I introduced a guard for recognized tool failure messages. The agent returns these errors directly without requesting another model-generated response or storing the failed interaction.

Three simulated failure scenarios and one actual invalid calculation request were tested successfully.

[Tool failure regression](../results/memory_agent_failure_regression.txt)

### 9.4 Keyword mismatch

The initial calculation recall failed because the search keyword did not match the wording of the stored request.

Controlled keyword expansion addressed the observed arithmetic vocabulary mismatch.

Twelve keyword expansion tests passed. The ten existing memory search tests also passed after the modification.

### 9.5 Repeated storage of recall answers

The initial agent stored generated recall answers as new conversation records. This could introduce unnecessary records and allow unsupported generated information to influence later retrieval.

I introduced a storage guard for requests that use the memory search tool and end with a question mark.

Five actual model requests were tested using an isolated database.

| Test | Expected records | Actual records |
|---|---:|---:|
| Store name | 1 | 1 |
| Recall name | 1 | 1 |
| Request unknown information | 1 | 1 |
| Store new information | 2 | 2 |
| Recall new information | 2 | 2 |

Only the two original information statements and their associated responses were retained.

The favourite colour used in this test was sample data.

![Storage protection](../screenshots/part_b_06_storage_protection.png)

[Storage protection regression](../results/memory_storage_protection_regression.txt)

## 10. Testing Summary

| Test category | Result | Assessment method |
|---|---|---|
| SQLite functional verification | 16/16 | Automated assertions |
| Memory search verification | 10/10 | Automated assertions |
| Tool failure protection | 4/4 | Three simulated tests and one manually assessed actual request |
| Keyword expansion | 12/12 | Automated assertions |
| Storage protection | 5/5 | Automated record checks and manual response assessment |
| Final Calculator and memory integration | 3/3 | Manual assessment |
| Cross-process persistence | Passed | Storage checks and manual recall assessment |
| Matched memory comparison | Passed | Manual response assessment |

### Initial and final integration comparison

| Test | Initial result | Final result |
|---|---|---|
| Calculator execution | Fail | Pass |
| Previous calculation recall | Fail | Pass |
| Unknown information handling | Pass | Pass |
| Total | 1/3 | 3/3 |

The improvements addressed the observed integration failures. These results describe the selected test cases only and should not be interpreted as general LLM accuracy.

## 11. Reproducibility

The implementation was tested using Windows, Python 3.11.9 and the local llama3.2:3b Ollama model.

From the Lab-06-AI-Agents directory, activate the dedicated Python environment:

    .\agent_env\Scripts\Activate.ps1

Run the matched without-memory demonstration:

    python scripts/demo_without_memory_matched.py

Run the SQLite and memory search tests:

    python tests/verify_sqlite_memory.py
    python tests/verify_memory_search_tool.py
    python tests/verify_memory_keyword_expansion.py

Run the storage and failure protection tests:

    python tests/verify_memory_storage_protection.py
    python tests/verify_memory_agent_failures.py

Run the Calculator and memory integration demonstration:

    python scripts/demo_calculator_memory_integration.py

Ollama must be running for tests that use the actual model. The Calculator integration requires an interactive Windows desktop without multiple Calculator windows.

The persistence demonstration uses a dedicated database. Its store mode requires a fresh test database. Existing database contents should be reviewed or backed up before any reset.

## 12. Privacy and Limitations

The conversation database and temporary generated files are excluded from Git tracking.

Regression tests use isolated databases to avoid modifying the main conversation database.

The current implementation has several limitations:

- Keyword retrieval does not provide general semantic matching.
- Keyword expansion covers only selected arithmetic variants.
- The recall storage guard depends on memory tool usage and question-mark punctuation.
- The tool failure guard recognizes selected error prefixes.
- Assistant responses remain part of stored conversation history.
- Previously stored incorrect records are not automatically corrected.
- The implementation is designed for a local single-user demonstration.
- Model-generated responses may vary between executions.
- Windows Calculator integration depends on desktop availability.

The screenshots show saved execution outputs. Some outputs were filtered for readability while the original execution reports were retained.

## 13. Individual Reflection

This activity helped me understand the difference between an LLM processing an individual request and an agent using external persistent memory.

The initial failures showed that retrieving the correct information does not necessarily guarantee a correct generated response. I also observed that tool failures need to be handled explicitly rather than relying entirely on the model to interpret them.

The regression tests helped me verify the improvements without changing the original conversation database.

Through this implementation, I developed a better understanding of persistent storage, tool coordination, response grounding, error handling and the importance of evaluating an AI agent beyond its final text response.

## 14. Conclusion

The Cognivex AI memory agent successfully demonstrated persistent conversation storage, keyword-based retrieval, cross-process recall and Calculator integration in the selected test scenarios.

The improvements addressed the observed retrieval, grounding, connection management and storage issues while retaining the original local SQLite architecture.

This implementation provides a foundation for Part C, which introduces retrieval-augmented generation into the agent.
