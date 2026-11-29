$ErrorActionPreference = "Stop"

$python = Join-Path $PSScriptRoot "rag_env\Scripts\python.exe"
$app = Join-Path $PSScriptRoot "app\streamlit_app.py"

if (-not (Test-Path $python)) {
    throw "Create the rag_env virtual environment first."
}

& $python -m streamlit run $app --server.maxUploadSize=25
