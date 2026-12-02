$ErrorActionPreference = "Stop"

$python = Join-Path $PSScriptRoot "agent_env\Scripts\python.exe"
$source = Join-Path $PSScriptRoot "src"

if (-not (Test-Path -LiteralPath $python)) {
    throw "Python environment not found. Complete the setup instructions in README.md."
}

$previousPythonPath = $env:PYTHONPATH

Push-Location $PSScriptRoot

try {
    $env:PYTHONPATH = $source

    & $python -m cognivex.agents.calculator_agent

    if ($LASTEXITCODE -ne 0) {
        throw "Agent exited with code $LASTEXITCODE."
    }
}
finally {
    $env:PYTHONPATH = $previousPythonPath
    Pop-Location
}
