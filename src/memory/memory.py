
import sqlite3
from uuid import uuid4
from datetime import datetime, timezone

DB_PATH = "campus_memory.db"


def initialize_database():
    with sqlite3.connect(DB_PATH) as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS memories (
                memory_id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                type TEXT NOT NULL,
                category TEXT NOT NULL,
                text TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'active',
                superseded_by TEXT,
                created_at TEXT NOT NULL
            )
        """)

def add_memory(user_id:str,category:str, text:str):
    memory_id =str(uuid4())
    created_at = datetime.now(timezone.utc).isoformat()

    with sqlite3.connect(DB_PATH) as connection:
        connection.execute(
            """
            INSERT INTO memories (
                memory_id,
                user_id,
                type,
                category,
                text,
                status,
                superseded_by,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                memory_id,
                user_id,
                "semantic",
                category,
                text,
                "active",
                None,
                created_at
            )
        )

    return memory_id

def get_memory(user_id:str):
    with sqlite3.connect(DB_PATH) as connection:
        connection.row_factory = sqlite3.Row

        cursor = connection.execute(
            """
            SELECT *
            FROM memories
            WHERE user_id = ?
            AND status = 'active'
            ORDER BY created_at DESC
            """,
            (user_id,)
        )

        memories = [dict(row) for row in cursor.fetchall()]

    return memories


def update_memory(user_id: str, category: str, new_text: str):
    new_memory_id = str(uuid4())
    created_at = datetime.now(timezone.utc).isoformat()

    with sqlite3.connect(DB_PATH) as connection:

        # Find existing active memories in this category
        cursor = connection.execute(
            """
            SELECT memory_id
            FROM memories
            WHERE user_id = ?
            AND category = ?
            AND status = 'active'
            """,
            (user_id, category)
        )

        old_memories = cursor.fetchall()

        # Insert the new active memory
        connection.execute(
            """
            INSERT INTO memories (
                memory_id, user_id, type, category,
                text, status, superseded_by, created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                new_memory_id,
                user_id,
                "semantic",
                category,
                new_text,
                "active",
                None,
                created_at
            )
        )

        # Supersede the previous active memories
        for (old_memory_id,) in old_memories:
            connection.execute(
                """
                UPDATE memories
                SET status = 'superseded',
                    superseded_by = ?
                WHERE memory_id = ?
                AND user_id = ?
                """,
                (new_memory_id, old_memory_id, user_id)
            )

    return new_memory_id



if __name__ == "__main__":
    initialize_database()
    print("Memory database initialized successfully.")

    memory1 = add_memory(
        user_id="student_01",
        category="citation_style",
        text="IEEE"
    )

    memory2 = add_memory(
        user_id="student_01",
        category="research_focus",
        text="Agentic AI"
    )

    memories = get_memory(user_id="student_01")

    print("Memory 1:", memory1)
    print("Memory 2:", memory2)
    for memory in memories:
        print(
            f"category:" ,{memory['category']}
        )

    print("BEFORE UPDATE")
    for memory in get_memory("student_01"):
        print(memory["category"], ":", memory["text"])

    update_memory(
        user_id="student_01",
        category="citation_style",
        new_text="APA"
    )

    print("\nAFTER UPDATE")
    for memory in get_memory("student_01"):
        print(memory["category"], ":", memory["text"])

    ###############
    with sqlite3.connect(DB_PATH) as connection:
        rows = connection.execute(
        """
        SELECT category, text, status, superseded_by
        FROM memories
        WHERE user_id = ?
        AND category = ?
        """,
        ("student_01", "citation_style")
    ).fetchall()

    for row in rows:
        print(row)