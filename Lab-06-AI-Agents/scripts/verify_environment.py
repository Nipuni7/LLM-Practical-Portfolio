"""Verify the runtime environment and source syntax for Cognivex AI."""

import ast
import importlib
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]

checks = [
    ("LangChain", "langchain", None),
    ("LangChain Core", "langchain_core", None),
    ("ChatOllama", "langchain_ollama", "ChatOllama"),
    ("Ollama Embeddings", "langchain_ollama", "OllamaEmbeddings"),
    ("Ollama Client", "ollama", "Client"),
    ("Tool Decorator", "langchain_core.tools", "tool"),
    ("Human Message", "langchain_core.messages", "HumanMessage"),
    ("System Message", "langchain_core.messages", "SystemMessage"),
    ("Tool Message", "langchain_core.messages", "ToolMessage"),
    ("PyAutoGUI", "pyautogui", None),
    ("PyGetWindow", "pygetwindow", None),
    ("ChromaDB", "chromadb", None),
    ("LangChain Chroma", "langchain_chroma", "Chroma"),
    ("Google API Client", "googleapiclient.discovery", "build"),
    ("Google Credentials", "google.oauth2.credentials", "Credentials"),
    ("Google OAuth Flow", "google_auth_oauthlib.flow", "InstalledAppFlow"),
    ("Google Auth HTTP", "google_auth_httplib2", None),
    ("Dotenv", "dotenv", "load_dotenv"),
    ("Timezone", "zoneinfo", "ZoneInfo"),
    ("SQLite", "sqlite3", None),
]

failures = []

print("\n=== PYTHON RUNTIME ===")
print("Python:", sys.version.split()[0])
print("Interpreter:", sys.executable)

print("\n=== LIBRARY AND COMPONENT IMPORT CHECK ===")

for label, module_name, attribute in checks:
    try:
        module = importlib.import_module(module_name)

        if attribute is not None:
            getattr(module, attribute)

        print(f"PASS - {label}")

    except Exception as error:
        failures.append(label)
        print(f"FAIL - {label}: {type(error).__name__}: {error}")


print("\n=== TIMEZONE FUNCTIONAL CHECK ===")

try:
    from zoneinfo import ZoneInfo

    timezone = ZoneInfo("Asia/Colombo")
    print(f"PASS - {timezone.key}")

except Exception as error:
    failures.append("Timezone functional check")
    print(f"FAIL - {error}")


print("\n=== SQLITE FUNCTIONAL CHECK ===")

try:
    import sqlite3

    with sqlite3.connect(":memory:") as connection:
        result = connection.execute("SELECT 25 * 4").fetchone()[0]

    if result != 100:
        raise ValueError("Unexpected SQLite result")

    print("PASS - In-memory SQLite query")

except Exception as error:
    failures.append("SQLite functional check")
    print(f"FAIL - {error}")


print("\n=== PYTHON SOURCE SYNTAX CHECK ===")

source_files = sorted((PROJECT_ROOT / "src").rglob("*.py"))
syntax_failures = 0

for source_file in source_files:
    relative_path = source_file.relative_to(PROJECT_ROOT)

    try:
        source = source_file.read_text(encoding="utf-8-sig")
        ast.parse(source, filename=str(source_file))
        print(f"PASS - {relative_path}")

    except Exception as error:
        syntax_failures += 1
        print(f"FAIL - {relative_path}: {error}")


print("\n=== FINAL COMPATIBILITY SUMMARY ===")
print(f"Import checks: {len(checks)}")
print(f"Import and functional check failures: {len(failures)}")
print(f"Python source files: {len(source_files)}")
print(f"Source syntax failures: {syntax_failures}")

if failures or syntax_failures or len(source_files) != 27:
    print("\nLAB 06 COMPATIBILITY CHECK: FAIL")
    sys.exit(1)

print("\nLAB 06 COMPATIBILITY CHECK: PASS")
