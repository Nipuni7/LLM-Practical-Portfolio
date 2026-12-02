"""Check local LLM connectivity and a complete tool-calling cycle."""

import time

from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage, ToolMessage
from langchain_core.tools import tool


MODEL_NAME = "llama3.2:3b"
BASE_URL = "http://localhost:11434"


@tool
def multiply(a: int, b: int) -> int:
    """Multiply two integers and return the result."""
    return a * b


def main():
    print("\n=== LLM CONFIGURATION ===")
    print("Model:", MODEL_NAME)
    print("Server:", BASE_URL)
    print("Temperature: 0")

    llm = ChatOllama(
        model=MODEL_NAME,
        base_url=BASE_URL,
        temperature=0,
        client_kwargs={"timeout": 180},
    )

    print("\n=== BASIC LLM RESPONSE TEST ===")

    start = time.perf_counter()

    response = llm.invoke(
        "Reply with exactly the word READY."
    )

    elapsed = time.perf_counter() - start

    print("Response:", response.content)
    print(f"Latency: {elapsed:.3f} seconds")

    if not isinstance(response.content, str) or not response.content.strip():
        raise RuntimeError("No usable LLM response received.")

    print("LLM response generation: PASS")

    print("\n=== TOOL REGISTRATION ===")

    agent = llm.bind_tools([multiply])

    print("Registered tool:", multiply.name)

    print("\n=== TOOL SELECTION TEST ===")

    request = HumanMessage(
        content="Use the multiply tool to calculate 25 multiplied by 4."
    )

    start = time.perf_counter()

    tool_response = agent.invoke([request])

    elapsed = time.perf_counter() - start

    print(f"Tool selection latency: {elapsed:.3f} seconds")
    print("Tool calls:", tool_response.tool_calls)

    if len(tool_response.tool_calls) != 1:
        raise RuntimeError("Expected exactly one tool call.")

    call = tool_response.tool_calls[0]

    if call["name"] != "multiply":
        raise RuntimeError("Incorrect tool selected.")

    print("Tool selection: PASS")

    arguments = call["args"]

    print("\n=== TOOL ARGUMENT VERIFICATION ===")
    print("Arguments:", arguments)

    if not isinstance(arguments, dict) or set(arguments) != {"a", "b"}:
        raise RuntimeError("Unexpected tool argument structure.")

    normalized_arguments = {}

    for key, value in arguments.items():
        if type(value) is int:
            normalized_arguments[key] = value

        elif isinstance(value, str):
            import re

            if not re.fullmatch(r"[+-]?[0-9]+", value.strip()):
                raise RuntimeError(f"Invalid integer string: {key}")

            normalized_arguments[key] = int(value.strip())

        else:
            raise RuntimeError(f"Unsupported argument type: {key}")

    print("Normalized arguments:", normalized_arguments)

    if sorted(normalized_arguments.values()) != [4, 25]:
        raise RuntimeError("Incorrect tool argument values.")

    arguments = normalized_arguments

    print("Tool arguments: PASS")

    print("\n=== TOOL EXECUTION TEST ===")

    result = multiply.invoke(arguments)

    print("Expected result: 100")
    print("Actual result:", result)

    if result != 100:
        raise RuntimeError("Incorrect tool execution result.")

    print("Tool execution: PASS")

    print("\n=== FINAL RESPONSE GENERATION ===")

    messages = [
        request,
        tool_response,
        ToolMessage(
            content=str(result),
            tool_call_id=call["id"],
        ),
    ]

    start = time.perf_counter()

    final_response = llm.invoke(messages)

    elapsed = time.perf_counter() - start

    print("Final response:", final_response.content)
    print(f"Final response latency: {elapsed:.3f} seconds")

    if "100" not in str(final_response.content):
        raise RuntimeError("Final response does not contain the expected result.")

    print("Final response verification: PASS")

    print("\n=== FINAL VERIFICATION SUMMARY ===")
    print("LLM response generation: PASS")
    print("Tool registration: PASS")
    print("Tool selection: PASS")
    print("Tool arguments: PASS")
    print("Tool execution: PASS")
    print("Final response: PASS")

    print("\nOLLAMA TOOL-CALLING VERIFICATION: PASS")


if __name__ == "__main__":
    main()

