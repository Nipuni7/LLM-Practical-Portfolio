
"""SQLite Memory Module for Cognivex AI.

PUSL3205 - Lab 06 - Part B
Stores and retrieves AI agent conversation history.
"""

import sqlite3
from contextlib import closing
from datetime import datetime
from pathlib import Path


# ---------------------------------------------------------
# Database Configuration
# ---------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[3]

DATABASE_DIRECTORY = PROJECT_ROOT / "data" / "memory"
DATABASE_PATH = DATABASE_DIRECTORY / "cognivex_memory.db"


# ---------------------------------------------------------
# Initialize Database
# ---------------------------------------------------------

def initialize_database() -> None:
    """Create the SQLite database and memory table if needed."""

    DATABASE_DIRECTORY.mkdir(
        parents=True,
        exist_ok=True,
    )

    with closing(sqlite3.connect(DATABASE_PATH)) as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS conversation_memory (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_message TEXT NOT NULL,
                assistant_response TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )

        connection.commit()


# ---------------------------------------------------------
# Save Conversation
# ---------------------------------------------------------

def save_interaction(
    user_message: str,
    assistant_response: str,
) -> int:
    """Save a conversation interaction and return its ID."""

    if not user_message.strip():
        raise ValueError("User message cannot be empty.")

    if not assistant_response.strip():
        raise ValueError("Assistant response cannot be empty.")

    initialize_database()

    timestamp = datetime.now().astimezone().isoformat()

    with closing(sqlite3.connect(DATABASE_PATH)) as connection:
        cursor = connection.execute(
            """
            INSERT INTO conversation_memory (
                user_message,
                assistant_response,
                created_at
            )
            VALUES (?, ?, ?)
            """,
            (
                user_message,
                assistant_response,
                timestamp,
            ),
        )

        connection.commit()

        return cursor.lastrowid


# ---------------------------------------------------------
# Retrieve Recent Conversations
# ---------------------------------------------------------

def get_recent_interactions(limit: int = 5) -> list[dict]:
    """Retrieve the most recent stored conversations."""

    if not 1 <= limit <= 100:
        raise ValueError("Limit must be between 1 and 100.")

    initialize_database()

    with closing(sqlite3.connect(DATABASE_PATH)) as connection:
        connection.row_factory = sqlite3.Row

        rows = connection.execute(
            """
            SELECT
                id,
                user_message,
                assistant_response,
                created_at
            FROM conversation_memory
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()

    return [dict(row) for row in rows]


# ---------------------------------------------------------
# Search Conversation Memory
# ---------------------------------------------------------

def search_interactions(
    keyword: str,
    limit: int = 10,
) -> list[dict]:
    """Search saved conversations using a literal keyword."""

    if not keyword.strip():
        raise ValueError("Search keyword cannot be empty.")

    if not 1 <= limit <= 100:
        raise ValueError("Limit must be between 1 and 100.")

    initialize_database()

    # Escape SQL LIKE wildcard characters.
    escaped_keyword = (
        keyword.strip()
        .replace("!", "!!")
        .replace("%", "!%")
        .replace("_", "!_")
    )

    search_pattern = f"%{escaped_keyword}%"

    with closing(sqlite3.connect(DATABASE_PATH)) as connection:
        connection.row_factory = sqlite3.Row

        rows = connection.execute(
            """
            SELECT
                id,
                user_message,
                assistant_response,
                created_at
            FROM conversation_memory
            WHERE user_message LIKE ? ESCAPE '!'
               OR assistant_response LIKE ? ESCAPE '!'
            ORDER BY id DESC
            LIMIT ?
            """,
            (
                search_pattern,
                search_pattern,
                limit,
            ),
        ).fetchall()

    return [dict(row) for row in rows]


# ---------------------------------------------------------
# Database Initialization Test
# ---------------------------------------------------------

if __name__ == "__main__":
    initialize_database()

    print("SQLite memory database initialized successfully.")
    print(f"Database location: {DATABASE_PATH}")
    print(
        f"Recent interactions: "
        f"{len(get_recent_interactions())}"
    )

