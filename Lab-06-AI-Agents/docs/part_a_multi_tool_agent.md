# Part A - Multi-Tool AI Agent

## 1. Objective

The aim of this activity was to extend the Calculator
Agent into a desktop assistant capable of selecting and
executing multiple tools through natural-language requests.

The implementation uses a locally hosted language model
with LangChain and Ollama.

## 2. Registered Tools

| Tool | Function |
|---|---|
| open_calculator | Opens Windows Calculator |
| calculate_expression | Performs and reads arithmetic calculations |
| get_current_datetime | Retrieves the local date, day, time and timezone |
| write_to_notepad | Writes text into a dedicated Notepad document |
| search_files | Searches a specified directory by filename or extension |
| create_text_file | Creates a text file in the generated output directory |
| get_system_information | Retrieves operating system, CPU and memory information |

All seven tools were successfully registered and their
argument schemas were verified.

## 3. Agent Workflow

1. The user enters a natural-language request.
2. Llama 3.2 3B interprets the request.
3. The model selects a registered tool and its arguments.
4. The agent validates the selected action.
5. The tool executes the requested operation.
6. The actual tool result is returned to the user.

The final implementation returns tool results directly
instead of asking the model to summarize them again.

This design reduces the risk of losing information or
introducing unsupported claims during response generation.

## 4. Implementation and Safety

### Calculator

The Calculator implementation performs arithmetic through
the Windows application and reads its displayed result
using Windows UI Automation.

Further implementation details are documented in
[Calculator Agent](part_a_calculator.md).

### Date and Time

The date and time tool retrieves local information using
the Asia/Colombo timezone.

The final response includes the date, day, time and timezone.

### Notepad

The Notepad tool creates a dedicated document and verifies
the saved content after typing.

Window identification and focus checks reduce the risk of
typing into an unrelated document.

### File Search

The search tool supports filename and extension filtering.

Empty and whitespace-only directory arguments are rejected.
The agent also requires an explicitly supplied absolute
directory path before executing a file search.

A controlled directory containing synthetic files was used
instead of the example directory in the laboratory sheet.

### File Creation

Generated text files are stored in a dedicated local output
directory. The tool rejects unsupported filenames and
attempts to overwrite existing files.

Both test.txt and test_retest.txt were independently
verified to contain exactly Hello World.

### System Information

Windows system information is retrieved using Python,
Windows APIs and a PowerShell CIM query.

Physical memory is reported in GiB because the value is
calculated using powers of 1024.

## 5. Initial Integration Results

| Test | Function | Initial result |
|---|---|---|
| MT-01 | Calculator | PASS |
| MT-02 | Date and Time | PARTIAL |
| MT-03 | Notepad | PASS |
| MT-04 | File Search | PASS |
| MT-05 | File Creation | PARTIAL |
| MT-06 | System Information | PASS |
| MT-07 | Open Calculator | PASS |
| MT-08 | Missing Directory Handling | FAIL |

Five tests passed, two were partially successful and
one failed during the initial integration session.

## 6. Debugging and Improvements

The initial integration tests identified several issues.

The date and time response omitted the day field.
The file creation response contained unnecessary JSON.

Both issues were addressed by returning the actual tool
results directly rather than generating a second response
with the language model.

The file search tool also accepted an empty directory
argument. Python interpreted this as the current working
directory, causing an unintended search.

Input validation was added at both the tool and agent
levels to address this behaviour.

The processor output was improved to display the actual
processor model where available. The physical memory
label and unit were also corrected.

Initial test reports were retained to document the
development and debugging process.

## 7. Final Regression Results

| Retest | Result |
|---|---|
| Missing directory rejection | PASS |
| Valid directory PDF search | PASS |
| Complete date and time response | PASS |
| File creation and response formatting | PASS |
| Corrected system information | PASS |

All five planned final interactive regression tests passed.

Additional verification included:

| Verification activity | Result |
|---|---|
| Core tool functional tests | 17/17 |
| Notepad functional tests | 11/11 |
| File search regression tests | 7/7 |
| Registered tools | 7/7 |
| Independent file content checks | 2/2 |

These counts refer to individual test activities performed
at different development stages. They are not a measure
of overall model accuracy.

## 8. Limitations

The desktop automation tools require a Windows environment.

Calculator and Notepad automation depend on application
availability, window identification and keyboard focus.

Calculator expressions are limited to supported operations
with two operands.

Notepad input currently supports printable ASCII text.

File searches require an explicit absolute directory path
and return a maximum of 50 matching files.

The agent does not currently maintain conversation memory
between requests.

The selected language model may still misunderstand
unfamiliar requests. Passing the planned tests does not
guarantee reliable behaviour for every possible input.

## 9. Learning Outcomes

This activity helped me understand how an LLM can select
external tools rather than generate every answer itself.

I learned that tool selection and successful tool execution
are separate aspects of agent reliability.

The debugging process demonstrated the importance of
validating model-generated arguments and checking actual
application behaviour.

Returning verified tool results directly also demonstrated
a practical trade-off between conversational flexibility
and response reliability.

## 10. Evidence

### Test Reports

- [Core tool verification](../results/core_tools_verification.txt)
- [Notepad verification](../results/notepad_functional_final.txt)
- [Tool registry verification](../results/tool_registry_verification.txt)
- [Initial integration tests](../results/multi_tool_integration_initial.txt)
- [File search regression](../results/file_search_regression.txt)
- [Corrected system information](../results/system_info_corrected.txt)
- [Final integration regression](../results/multi_tool_integration_final.txt)

### Screenshots

![Calculator](../screenshots/part_a_multitool_calculator.png)

![Date and Time](../screenshots/part_a_multitool_datetime.png)

![Notepad](../screenshots/part_a_multitool_notepad.png)

![File Search](../screenshots/part_a_multitool_file_search.png)

![File Creation](../screenshots/part_a_multitool_file_creation.png)

![System Information](../screenshots/part_a_multitool_system_info.png)

![Calculator Launch](../screenshots/part_a_multitool_open_calculator.png)

The screenshots include evidence from the initial
implementation and subsequent testing. Corrected response
behaviour is documented in the final regression report.
