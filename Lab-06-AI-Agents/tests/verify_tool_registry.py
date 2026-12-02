import sys
from pathlib import Path

root = Path("Lab-06-AI-Agents").resolve()
sys.path.insert(0, str(root / "src"))

from cognivex.agents.multi_tool_agent import (
    TOOLS,
    TOOL_REGISTRY,
)

expected = {
    "open_calculator",
    "calculate_expression",
    "get_current_datetime",
    "write_to_notepad",
    "search_files",
    "create_text_file",
    "get_system_information",
}

print("Multi-tool agent import: PASS")

print("\n=== REGISTERED TOOLS ===")

for index, tool in enumerate(TOOLS, 1):
    print(f"{index}. {tool.name}")

assert len(TOOLS) == 7
assert len(TOOL_REGISTRY) == 7
assert set(TOOL_REGISTRY) == expected

print("\n=== TOOL ARGUMENT SCHEMAS ===")

for tool in TOOLS:
    schema = tool.args_schema.model_json_schema()
    properties = schema.get("properties", {})
    required = schema.get("required", [])

    print(f"\nTool: {tool.name}")
    print("Arguments:", list(properties))
    print("Required:", required)

print("\n=== UPDATED IMPLEMENTATION CHECK ===")

notepad = TOOL_REGISTRY["write_to_notepad"]
calculator = TOOL_REGISTRY["calculate_expression"]

assert "dedicated" in notepad.description.lower()

print("Notepad dedicated document implementation: PASS")
print("Calculator tool module:", calculator.func.__module__)
print("Notepad tool module:", notepad.func.__module__)

print("\n=== REGISTRY SUMMARY ===")
print("Expected tools: 7")
print("Registered tools:", len(TOOL_REGISTRY))
print("Missing tools:", len(expected - set(TOOL_REGISTRY)))
print("Unexpected tools:", len(set(TOOL_REGISTRY) - expected))
print("MULTI-TOOL REGISTRY VERIFICATION: PASS")
