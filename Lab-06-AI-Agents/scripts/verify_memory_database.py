"""Verify SQLite conversation memory initialization."""

import sqlite3
import sys
from pathlib import Path

sys.path.insert(
    0,
    str(Path(__file__).resolve().parents[1] / "src")
)

from cognivex.memory.sqlite_memory import (
    DATABASE_PATH,
    initialize_database,
)

print("=== SQLITE MEMORY INITIALIZATION ===")

initialize_database()

assert DATABASE_PATH.is_file(), "Database file missing."

print("Database creation: PASS")
print(f"Database name: {DATABASE_PATH.name}")

with sqlite3.connect(DATABASE_PATH) as connection:
    integrity = connection.execute(
        "PRAGMA integrity_check"
    ).fetchone()[0]

    assert integrity == "ok"
    print("Database integrity: PASS")

    columns = connection.execute(
        "PRAGMA table_info(conversation_memory)"
    ).fetchall()

    expected = {
        "id",
        "user_message",
        "assistant_response",
        "created_at",
    }

    actual = {column[1] for column in columns}

    assert actual == expected, "Unexpected table schema."

    print("\n=== TABLE SCHEMA ===")

    for column in columns:
        print(f"{column[1]}: {column[2]}")

    count = connection.execute(
        "SELECT COUNT(*) FROM conversation_memory"
    ).fetchone()[0]

    print(f"\nStored interactions: {count}")
    print("Table schema verification: PASS")

print("\nSQLITE INITIALIZATION: PASS")
