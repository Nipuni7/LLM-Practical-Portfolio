"""Read the actual Windows Calculator display using UI Automation."""

import re
import subprocess
from decimal import Decimal


def read_calculator_result() -> str:
    """Retrieve and validate the current Calculator display."""

    command = """
    $ErrorActionPreference = 'Stop'

    Add-Type -AssemblyName UIAutomationClient
    Add-Type -AssemblyName UIAutomationTypes

    $root = [System.Windows.Automation.AutomationElement]::RootElement

    $condition = New-Object `
        System.Windows.Automation.PropertyCondition `
        -ArgumentList @(
            [System.Windows.Automation.AutomationElement]::NameProperty,
            'Calculator'
        )

    $windows = $root.FindAll(
        [System.Windows.Automation.TreeScope]::Children,
        $condition
    )

    if ($windows.Count -ne 1) {
        throw 'Expected exactly one Calculator window.'
    }

    $resultCondition = New-Object `
        System.Windows.Automation.PropertyCondition `
        -ArgumentList @(
            [System.Windows.Automation.AutomationElement]::AutomationIdProperty,
            'CalculatorResults'
        )

    $element = $windows[0].FindFirst(
        [System.Windows.Automation.TreeScope]::Descendants,
        $resultCondition
    )

    if ($null -eq $element) {
        throw 'Calculator display element not found.'
    }

    Write-Output $element.Current.Name
    """

    completed = subprocess.run(
        [
            "powershell.exe",
            "-NoProfile",
            "-NonInteractive",
            "-Command",
            command,
        ],
        capture_output=True,
        text=True,
        timeout=20,
        check=True,
    )

    raw_value = completed.stdout.strip()

    match = re.fullmatch(
        r"(?:Display is\s+)?"
        r"(-?(?:[0-9]{1,3}(?:,[0-9]{3})+|[0-9]+)"
        r"(?:\.[0-9]+)?)",
        raw_value,
    )

    if not match:
        raise ValueError(
            f"Unsupported Calculator display: {raw_value}"
        )

    numeric_value = match.group(1).replace(",", "")

    Decimal(numeric_value)

    return numeric_value


if __name__ == "__main__":
    result = read_calculator_result()

    print("Actual Calculator result:", result)
    print("Expected result: 96")

    if Decimal(result) != Decimal("96"):
        raise RuntimeError("Unexpected Calculator result.")

    print("CALCULATOR RESULT READER: PASS")
