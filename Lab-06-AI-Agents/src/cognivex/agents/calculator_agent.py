
"""Windows Calculator AI Agent for Cognivex AI.

Lab 06 - Part A
Uses Ollama, LangChain, and PyAutoGUI to automate
basic arithmetic calculations in Windows Calculator.
"""

import re
import subprocess
import sys
import time

import pyautogui
import pygetwindow as gw

from langchain_core.tools import tool
from langchain_core.messages import (
    HumanMessage,
    SystemMessage,
    ToolMessage,
)
from langchain_ollama import ChatOllama
from decimal import Decimal

# Support direct script execution and package imports.
from pathlib import Path

SRC_ROOT = Path(__file__).resolve().parents[2]

if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from cognivex.core.calculator_reader import read_calculator_result


@tool
def open_calculator() -> str:
    """Open the Windows Calculator application."""
    if sys.platform != "win32":
        return "Calculator automation requires Windows."

    try:
        subprocess.Popen(["calc.exe"])
        return "Windows Calculator launched successfully."

    except OSError as exc:
        return f"Could not open Calculator: {exc}"


@tool
def calculate_expression(expression: str) -> str:
    """Calculate a basic arithmetic expression in Windows Calculator.

    Supports addition, subtraction, multiplication and division.
    Returns the actual numeric value from the Calculator display.
    Example: 25*4
    """

    if sys.platform != "win32":
        return "Error: Calculator automation requires Windows."

    expression = (
        expression.replace(" ", "")
        .replace("\u00d7", "*")
        .replace("\u00f7", "/")
        .replace("\u2212", "-")
    )

    pattern = (
        r"([0-9]+(?:\.[0-9]+)?)"
        r"([+\-*/])"
        r"([0-9]+(?:\.[0-9]+)?)"
    )

    match = re.fullmatch(pattern, expression)

    if not match or len(expression) > 40:
        return (
            "Error: Unsupported expression. "
            "Use a format such as 25+17 or 12*8."
        )

    left, operator, right = match.groups()

    if operator == "/" and Decimal(right) == 0:
        return "Error: Division by zero is not allowed."

    try:
        def find_calculator_windows():
            return [
                window
                for window in gw.getWindowsWithTitle("Calculator")
                if window.title.strip().casefold() == "calculator"
                and window.visible
            ]

        windows = find_calculator_windows()

        if len(windows) > 1:
            return "Error: Multiple Calculator windows are open."

        if not windows:
            subprocess.Popen(["calc.exe"])

        deadline = time.monotonic() + 15
        previous_handle = None
        stable_count = 0

        while time.monotonic() < deadline:
            windows = find_calculator_windows()

            if len(windows) == 1:
                handle = windows[0]._hWnd

                if handle == previous_handle:
                    stable_count += 1
                else:
                    previous_handle = handle
                    stable_count = 1

                if stable_count >= 4:
                    break
            else:
                previous_handle = None
                stable_count = 0

            time.sleep(0.5)

        if stable_count < 4:
            return (
                "Error: Calculator window did not stabilize. "
                f"Detected windows: {len(windows)}."
            )

        calculator_window = windows[0]

        if calculator_window.isMinimized:
            calculator_window.restore()

        if not calculator_window.isActive:
            calculator_window.activate()

        time.sleep(0.5)

        def verify_focus():
            if not calculator_window.isActive:
                raise RuntimeError("Calculator window lost focus.")

        verify_focus()
        pyautogui.press("esc")

        for char in expression:
            verify_focus()
            pyautogui.press(char)
            time.sleep(0.1)

        verify_focus()
        pyautogui.press("enter")

        time.sleep(0.5)

        result = read_calculator_result()

        return f"{expression} = {result}"

    except pyautogui.FailSafeException:
        return "Error: Calculator automation stopped by fail-safe."

    except Exception as exc:
        return f"Error: Calculator automation failed: {exc}"


def run_agent(model, user_request: str) -> str:
    """Process a user request using the registered Calculator tools."""

    available_tools = {
        "open_calculator": open_calculator,
        "calculate_expression": calculate_expression,
    }

    model_with_tools = model.bind_tools(
        list(available_tools.values())
    )

    messages = [
        SystemMessage(
            content=(
                "You are Cognivex AI, a Windows Calculator assistant. "
                "Use calculate_expression for arithmetic requests. "
                "Use open_calculator when asked to open Calculator. "
                "Do not calculate independently. "
                "Report only results returned by the tools. "
                "Explain tool errors without inventing answers."
            )
        ),
        HumanMessage(content=user_request),
    ]

    response = model_with_tools.invoke(messages)

    print("Requested tool calls:", response.tool_calls)

    if not response.tool_calls:
        return "No Calculator tool was selected. Please try again."

    if len(response.tool_calls) > 3:
        return "Too many tool calls requested."

    messages.append(response)

    results = []

    for call in response.tool_calls:
        name = call["name"]
        arguments = call["args"]

        print("Executing tool:", name)
        print("Arguments:", arguments)

        if name not in available_tools:
            result = "Error: Unknown tool rejected."

        else:
            try:
                result = available_tools[name].invoke(arguments)

            except Exception as exc:
                result = f"Error: Tool execution failed: {exc}"

        print("Tool result:", result)

        results.append(str(result))

        messages.append(
            ToolMessage(
                content=str(result),
                tool_call_id=call["id"],
            )
        )

        if str(result).startswith("Error:"):
            return str(result)

    messages.append(
        HumanMessage(
            content=(
                "Summarize the actual tool results accurately. "
                "Do not change the calculated values."
            )
        )
    )

    final_response = model.invoke(messages)

    print("Verified tool results:", "; ".join(results))

    return str(final_response.content)


def main() -> None:
    """Run the interactive Windows Calculator assistant."""

    print("=" * 55)
    print("COGNIVEX AI - CALCULATOR AGENT")
    print("Lab 06 - Part A")
    print("=" * 55)

    model = ChatOllama(
        model="llama3.2:3b",
        temperature=0,
        client_kwargs={"timeout": 180},
    )

    print("Enter a calculation or type exit to quit.")

    while True:
        try:
            request = input("\nYou: ").strip()

            if request.lower() in {"exit", "quit"}:
                print("Calculator Agent closed.")
                break

            if not request:
                continue

            answer = run_agent(model, request)

            print("Cognivex AI:", answer)

        except (KeyboardInterrupt, EOFError):
            print("\nCalculator Agent closed.")
            break

        except Exception as exc:
            print("Agent error:", exc)


if __name__ == "__main__":
    main()
