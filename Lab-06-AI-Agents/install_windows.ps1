$ErrorActionPreference = "Stop"

Push-Location $PSScriptRoot

try {
    Write-Host "`n=== COGNIVEX AI SETUP ==="

    $python = Join-Path $PSScriptRoot "agent_env\Scripts\python.exe"

    if (-not (Test-Path -LiteralPath $python)) {

        if (-not (Get-Command py -ErrorAction SilentlyContinue)) {
            throw "Install Python 3.11 before continuing."
        }

        Write-Host "Creating Python virtual environment..."

        py -3.11 -m venv agent_env

        if ($LASTEXITCODE -ne 0) {
            throw "Virtual environment creation failed."
        }
    }
    else {
        Write-Host "Existing virtual environment retained."
    }

    & $python -c "import sys; assert sys.version_info[:2] == (3, 11), 'Python 3.11 required'; print(sys.version)"

    if ($LASTEXITCODE -ne 0) {
        throw "Python version verification failed."
    }

    Write-Host "`nInstalling required dependencies..."

    & $python -m pip install -r requirements.txt

    if ($LASTEXITCODE -ne 0) {
        throw "Dependency installation failed."
    }

    & $python -m pip check

    if ($LASTEXITCODE -ne 0) {
        throw "Dependency compatibility check failed."
    }

    $directories = @(
        "config\private",
        "data\generated",
        "data\memory",
        "data\auth",
        "workflows\private",
        "results",
        "screenshots"
    )

    foreach ($directory in $directories) {
        New-Item -ItemType Directory `
            -Path $directory -Force | Out-Null
    }

    Write-Host "`n=== LOCAL MODEL REQUIREMENTS ==="

    if (Get-Command ollama -ErrorAction SilentlyContinue) {
        ollama list
    }
    else {
        Write-Warning "Ollama is not installed or available on PATH."
    }

    Write-Host "`nRequired models:"
    Write-Host "ollama pull llama3.2:3b"
    Write-Host "ollama pull qwen3-embedding:0.6b"

    Write-Host "`nAdditional configuration:"
    Write-Host "- Prepare the Lab 05 university knowledge base."
    Write-Host "- Configure private Google OAuth credentials."
    Write-Host "- Configure a dedicated test calendar."
    Write-Host "- Install Docker and configure n8n for workflow automation."

    Write-Host "`nPython setup completed." -ForegroundColor Green
    Write-Host "Refer to README.md for execution instructions."
}
finally {
    Pop-Location
}
