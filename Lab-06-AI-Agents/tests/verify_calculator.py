import sys
from pathlib import Path

root = Path("Lab-06-AI-Agents").resolve()
sys.path.insert(0, str(root / "src"))

from cognivex.agents.calculator_agent import (
    calculate_expression,
    open_calculator,
    run_agent,
)
from cognivex.core.calculator_reader import read_calculator_result

print("Calculator module imports: PASS")

tests = [
    ("10/0", "Error: Division by zero"),
    ("10/0.0", "Error: Division by zero"),
    ("2+3*4", "Error: Unsupported expression"),
    ("abc", "Error: Unsupported expression"),
    ("", "Error: Unsupported expression"),
]

passed = 0

print("\n=== INPUT VALIDATION REGRESSION ===")

for expression, expected in tests:
    result = calculate_expression.invoke(
        {"expression": expression}
    )

    if not result.startswith(expected):
        raise AssertionError(
            f"Unexpected result for {expression!r}: {result}"
        )

    print(f"PASS - {expression!r}: {result}")
    passed += 1

print("\n=== TERMINAL FORMATTING CHECK ===")

source = (
    root / "src/cognivex/agents/calculator_agent.py"
).read_text(encoding="utf-8-sig")

assert 'input("\\nYou: ")' in source
assert 'print("\\nCalculator Agent closed.")' in source

print("Prompt formatting: PASS")
print("Exit formatting: PASS")

print("\n=== WINDOWS CALCULATOR REGRESSION ===")
print("Do not use the keyboard or mouse.")

result = calculate_expression.invoke(
    {"expression": "25*4"}
)

print("Expected result: 25*4 = 100")
print("Actual result:", result)

if result != "25*4 = 100":
    raise AssertionError("Calculator regression failed.")

passed += 1

print("\n=== REGRESSION SUMMARY ===")
print(f"Regression tests passed: {passed}/6")
print("CALCULATOR REGRESSION: PASS")
