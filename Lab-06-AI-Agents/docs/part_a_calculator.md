# Part A - Calculator Agent

## 1. Objective

The aim of this activity was to develop an LLM-based agent
that can interact with the Windows Calculator application
through external tools.

The agent was designed to interpret user requests, select
an appropriate tool, perform arithmetic operations and
return the result obtained from the application.

## 2. Technologies Used

| Technology | Purpose |
|---|---|
| Python 3.11.9 | Application development |
| LangChain | Tool registration and agent execution |
| Ollama | Local LLM execution |
| Llama 3.2 3B | Request interpretation and tool selection |
| PyAutoGUI | Keyboard interaction with Calculator |
| PyGetWindow | Window detection and activation |
| Windows UI Automation | Reading the actual Calculator result |
| Decimal | Numeric validation |

## 3. Implementation

Two tools were implemented:

- `open_calculator`: launches the Windows Calculator.
- `calculate_expression`: validates an arithmetic expression,
  interacts with Calculator and reads the displayed result.

The initial implementation used a fixed arithmetic request.
This was later extended into an interactive terminal-based
agent that accepts multiple user requests.

The calculation is performed using Windows Calculator rather
than relying solely on the language model's arithmetic ability.

## 4. Agent Execution Workflow

1. The user enters a natural-language request.
2. The LLM interprets the request.
3. The model selects a registered tool.
4. The selected tool validates and processes its input.
5. Windows Calculator performs the operation.
6. Windows UI Automation reads the displayed result.
7. The tool result is returned to the LLM.
8. The agent presents the result to the user.

## 5. Input Validation and Safety

The Calculator tool includes validation for unsupported
expressions, invalid text, empty inputs and division by zero.

Window detection and focus checks reduce the risk of sending
keyboard input to an unintended application.

The implementation also rejects ambiguous situations where
multiple Calculator windows are detected.

## 6. Testing and Results

| Test | Expected outcome | Observed outcome |
|---|---|---|
| 25 * 4 | 100 | 100 |
| 25 + 17 | 42 | 42 |
| 85 - 37 | 48 | 48 |
| 144 / 12 | 12 | 12 |
| 5.5 * 2 | 11 | 11 |
| 10 - 25 | -15 | -15 |
| 10 / 0 | Reject request | Rejected |
| 2 + 3 * 4 | Reject unsupported expression | Rejected |

All eight planned interactive tests passed.

Following implementation improvements, six regression tests
also passed. These included five input-validation checks
and one calculation using the actual Windows application.

The standalone Calculator launch tool was tested separately.
The test confirmed that a Calculator window was opened and
became stable.

These results describe the selected test cases rather than
the overall accuracy of the agent.

## 7. Debugging and Improvements

During regression testing, the agent encountered a Calculator
window detection error.

The diagnostic process identified duplicate Calculator windows.
Resetting the application alone did not consistently resolve
the startup issue.

The window detection logic was therefore improved using:

- Exact window-title matching.
- Visible-window filtering.
- A 15-second startup timeout.
- Repeated checks for a stable window handle.

After these changes, the final regression test passed.

The multiple-window safety restriction was retained rather
than removed to make the test pass.

## 8. Limitations

The implementation depends on a Windows desktop environment
and an available Calculator application.

Only simple arithmetic expressions containing two operands
and one supported operator are accepted.

The current result extraction method depends on the expected
Windows Calculator interface and numeric display format.

GUI automation may be affected by application focus changes,
multiple windows or operating-system interface updates.

Although the selected interactive tests passed, further
testing would be needed to assess performance across a
wider range of natural-language requests.

## 9. Learning Outcomes

Through this activity, I developed a better understanding
of how language models interact with external tools.

I learned that an agent's reliability depends not only on
the language model but also on input validation, tool
execution and verification of the returned result.

The window detection issue demonstrated the importance of
testing application behaviour under different conditions.

This activity also helped me understand the difference
between a model generating an answer and an agent obtaining
a result through an external application.

## 10. Evidence

### Test Reports

- [Baseline test](../results/calculator_baseline.txt)
- [Result extraction test](../results/calculator_reader_verification.txt)
- [Integrated test](../results/calculator_integrated_test.txt)
- [Interactive tests](../results/calculator_interactive_test.txt)
- [Edge-case tests](../results/calculator_edge_case_test.txt)
- [Initial regression attempt](../results/calculator_regression_initial.txt)
- [Final regression test](../results/calculator_regression_final.txt)
- [Standalone launch test](../results/calculator_launch_test.txt)
- [Structured test summary](../results/calculator_test_summary.csv)

### Screenshots

![Calculator multiplication](../screenshots/part_a_calculator_interactive.png)

![Calculator launch](../screenshots/part_a_calculator_launch.png)

![Division by zero validation](../screenshots/part_a_calculator_division_by_zero.png)

![Unsupported expression validation](../screenshots/part_a_calculator_invalid_expression.png)

Additional arithmetic test screenshots are available in the
screenshots directory.
