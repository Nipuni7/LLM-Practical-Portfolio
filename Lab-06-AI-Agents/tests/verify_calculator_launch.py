import sys
import time
from pathlib import Path

import pygetwindow as gw

root = Path("Lab-06-AI-Agents").resolve()
sys.path.insert(0, str(root / "src"))

from cognivex.agents.calculator_agent import open_calculator


def find_calculator_windows():
    return [
        window
        for window in gw.getWindowsWithTitle("Calculator")
        if window.title.strip().casefold() == "calculator"
        and window.visible
    ]


before = find_calculator_windows()

print("Calculator windows before execution:", len(before))

if before:
    raise RuntimeError("Calculator reset was incomplete.")

result = open_calculator.invoke({})

print("Tool response:", result)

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

print("Calculator windows after execution:", len(windows))

if stable_count < 4:
    raise AssertionError(
        "Calculator window did not stabilize."
    )

print("Actual application launch: PASS")
print("Stable window detection: PASS")
print("STANDALONE CALCULATOR TOOL: PASS")
