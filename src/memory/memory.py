
import sqlite3
from uuid import uuid4
from datetime import datetime, timezone
from src.observability import traceable_run

DB_PATH = "campus_memory.db"
AUTHORIZED_AGENTS = { "research_agent","synthesis_agent" }



def initialize_database():
    with sqlite3.connect(DB_PATH) as connection:
        connection.execute("PRAGMA foreign_keys = ON")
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
    # for phase 2 of the project new columns came but the database is still there
        columns = {
            row[1]
            for row in connection.execute(
                "PRAGMA table_info(memories)"
            )
        }

        # adding new columns
        new_columns = {
            "scope" : "TEXT NOT NULL DEFAULT 'private'",
            "created_by" : "TEXT NOT NULL DEFAULT 'research_agent'",
            "approved_by" : "TEXT",
            "approved_at" : "TEXT",
            "updated_at":"TEXT"
        }

        for column, definition in new_columns.items():
                if column not in columns:
                    connection.execute(
                        f"ALTER TABLE memories "
                        f"ADD COLUMN {column} {definition}"
                    )

        ### for simulation the users
        connection.execute("""
            CREATE TABLE IF NOT EXISTS users(
            user_id TEXT PRIMARY KEY,
            display_name TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP)
            """
        )

        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS agent_handoffs (
            handoff_id TEXT PRIMARY KEY,
            task_id TEXT NOT NULL,
            from_agent TEXT NOT NULL,
            to_agent TEXT NOT NULL,
            handoff_summary TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'completed',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
            
            """
        )

        ### human appproval history
        connection.execute (
            """
            CREATE TABLE IF NOT EXISTS sharing_approvals(
            approval_id TEXT PRIMARY KEY,
            memory_id TEXT NOT NULL,
            user_id TEXT NOT NULL,
            decision TEXT NOT NULL
                CHECK(decision IN ('approved','rejected')),
            decided_at TEXT DEFAULT CURRENT_TIMESTAMP,    
            
            FOREIGN KEY(memory_id)
                REFERENCES memories(memory_id),

            FOREIGN KEY(user_id)
                REFERENCES users(user_id)            
            )            
            """
        )

        # Approved research artifacts
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS research_artifacts (
                artifact_id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                task_id TEXT UNIQUE,
                research_topic TEXT NOT NULL,
                content TEXT NOT NULL,
                approved_by TEXT NOT NULL,
                approved_at TEXT NOT NULL,

                CHECK (approved_by = user_id),

                FOREIGN KEY(user_id)
                    REFERENCES users(user_id),

                FOREIGN KEY(approved_by)
                    REFERENCES users(user_id)
            )
            """
        )

        connection.commit()

def register_demo_user():
    ### this is just for simulation of two users
    demo_users = [
        ("student_01", "Student 01"),
        ("student_02","Student 02")
    ]

    with sqlite3. connect(DB_PATH) as connection:
        connection.executemany(
            """
            INSERT OR IGNORE INTO users(
            user_id,
            display_name
            )
            VALUES (?,?)

            """
            ,demo_users
        )

        connection.commit()

def memory_db():
# This is to create a reusable database connection
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")

    return connection

def validate_user(user_id):
    with memory_db() as connection:
        user = connection.execute(
            """
            SELECT user_id
            FROM users
            WHERE user_id = ?
            """,
            (user_id,)

            ).fetchone()

        if user is None:
            raise PermissionError("Unknown user identity")

    return  True

def validate_agent(agent_name):
    if agent_name not in AUTHORIZED_AGENTS:
        raise PermissionError("Unauthorized Agent")

    return True

@traceable_run("private_memory_add", "tool")
def add_memory(user_id:str,
               category: str,
               text: str,
               agent_name: str = "research_agent"):
    # validation part
    validate_user(user_id)
    validate_agent(agent_name)
    if category.strip().casefold() == "approved research paper":
        raise PermissionError(
            "Approved research outlines must be stored "
            "in the research artifact repository"
        )

    memory_id = str(uuid4())
    created_at = datetime.now(timezone.utc).isoformat()
    type = "semantic"

    with memory_db() as connection:
        connection.execute(
            """
            INSERT INTO memories(
                memory_id,
                user_id,
                type,
                category,
                text,
                status,
                superseded_by,
                created_at,
                scope,
                created_by,
                updated_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            memory_id,
            user_id,
            type,
            category,
            text,
            "active",
            None,
            created_at,
            "private",
            agent_name,
            created_at

        )
    )
    return memory_id
@traceable_run("private_memory_get", "tool")
def get_memory(user_id:str,
               agent_name: str = "research_agent",
               target_user_id : str | None = None):
    validate_user(user_id)
    validate_agent(agent_name)

    if target_user_id is None:
        target_user_id = user_id

    if user_id != target_user_id:
        raise PermissionError("Cannot access another users private memories")

    with memory_db() as connection:
        cursor = connection.execute(
            """
            SELECT *
            FROM memories
            WHERE user_id = ?
            AND scope = 'private'
            AND status = 'active'
            ORDER BY created_at DESC
            """,
            (target_user_id,)
        )

        memories = [dict(row) for row in cursor.fetchall()]
    return memories
@traceable_run("private_memory_update", "tool")
def update_memory(user_id: str,
                  category: str,
                  new_text: str,
                  agent_name :str ="research_agent",
                  target_user_id: str | None = None
                  ):

    validate_user(user_id)
    validate_agent(agent_name)
    if category.strip().casefold() == "approved research paper":
        raise PermissionError(
            "Approved research outlines must be stored "
            "in the research artifact repository"
        )

    if target_user_id is None:
        target_user_id = user_id

    if target_user_id != user_id:
        raise PermissionError("Cannot update another users private memory")

    new_memory_id = str(uuid4())
    created_at = datetime.now(timezone.utc).isoformat()

    with memory_db() as connection:
        # prevent concurrent connections from interfering
        connection.execute("BEGIN IMMEDIATE")


        # Find existing active memories in this category
        cursor = connection.execute(
            """
            SELECT memory_id
            FROM memories
            WHERE user_id = ?
            AND category = ?
            AND scope = 'private'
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
                text, status, superseded_by, created_at,
                scope,created_by, updated_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?,?,?,?)
            """,
            (
                new_memory_id,
                user_id,
                "semantic",
                category,
                new_text,
                "active",
                None,
                created_at,
                "private",
                agent_name,
                created_at
            )
        )

        # Supersede the previous active memories
        for (old_memory_id,) in old_memories:
            connection.execute(
                """
                UPDATE memories
                SET status = 'superseded',
                    superseded_by = ?,
                    updated_at = ?
                WHERE memory_id = ?
                AND user_id = ?
                AND scope = 'private'
                AND status = 'active'
                """,
                (new_memory_id, created_at, old_memory_id, user_id)
            )

    return new_memory_id

@traceable_run("shared_memory_propose", "tool")
def propose_shared_memory(
        user_id: str,
        category: str,
        text: str,
        agent_name: str = "research_agent"
        ):

    validate_user(user_id)
    validate_agent(agent_name)

    if agent_name != "research_agent":
        raise PermissionError("The current Agent cannot propose shared Memory")

    allowed_categories = {
        "paper_metadata",
        "research_findings",
        "research_methodology",
        "research_evidence"
    }

    if category not in allowed_categories:
        raise PermissionError("Category is not permitted in the shared memory")

    if not text.strip():
        raise ValueError("Memory cannot be empty")

    memory_id = str(uuid4())
    created_at = datetime.now(timezone.utc).isoformat()

    with memory_db() as connection:
        connection.execute(
            """
            INSERT INTO memories(
            memory_id,
            user_id,
            type,
            category,
            text,
            status,
            superseded_by,
            created_at,
            scope,
            created_by,
            approved_by,
            approved_at,
            updated_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                memory_id,
                user_id,
                "semantic",
                category,
                text,
                "pending",
                None,
                created_at,
                "shared",
                agent_name,
                None,
                None,
                created_at
            )
        )
    return memory_id

@traceable_run("shared_memory_decide", "tool")
def decide_shared_memory(
        user_id: str,
        memory_id: str,
        decision : str
        ):

    validate_user(user_id)

    if decision not in {"approved","rejected"}:
        raise ValueError("Invalid approval decision")

    decided_at = datetime.now(timezone.utc).isoformat()
    approval_id = str(uuid4())

    with memory_db() as connection:
        connection.execute("BEGIN IMMEDIATE")
        # first retrieve the memory
        memory = connection.execute(
            """
            SELECT *
            FROM memories
            WHERE memory_id = ?
            AND scope = 'shared'
            """,
            (memory_id,)
        ).fetchone()

        if memory is None:
            raise ValueError("Shared memory not found")

        if memory["user_id"] != user_id:
            raise PermissionError("Only the memory owner could approve sharing")

        if memory["status"] != "pending":
            raise ValueError ("Memory is not pending approval")

        if decision == "approved":
            new_status = "active"
            approved_by = user_id
            approved_at = decided_at

        else:
            new_status = "rejected"
            approved_by = None
            approved_at = None
        # Update the memory
        connection.execute(
            """
            UPDATE memories
            SET status = ?,
                approved_by = ?,
                approved_at = ?,
                updated_at = ?
            WHERE memory_id = ?
            """,
            (
                new_status,
                approved_by,
                approved_at,
                decided_at,
                memory_id
            )
        )

        # Record the human decision
        connection.execute(
            """
            INSERT INTO sharing_approvals (
                approval_id,
                memory_id,
                user_id,
                decision,
                decided_at
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                approval_id,
                memory_id,
                user_id,
                decision,
                decided_at
            )
        )

    return new_status

@traceable_run("shared_memory_owner_read", "tool")
def get_owned_shared_memories(user_id: str):

    validate_user(user_id)

    with memory_db() as connection:

        cursor = connection.execute(
            """
            SELECT *
            FROM memories
            WHERE user_id = ?
            AND scope = 'shared'
            ORDER BY created_at DESC
            """,
            (user_id,)
        )

        memories = [
            dict(row)
            for row in cursor.fetchall()
        ]

    return memories

@traceable_run("shared_memory_get", "tool")
def get_shared_memories(
    user_id: str,
    agent_name: str = "research_agent"
):

    validate_user(user_id)
    validate_agent(agent_name)

    with memory_db() as connection:

        cursor = connection.execute(
            """
            SELECT *
            FROM memories
            WHERE scope = 'shared'
            AND status = 'active'
            AND approved_by = user_id
            AND approved_at IS NOT NULL
            ORDER BY created_at DESC
            """
        )

        memories = [dict(row) for row in cursor.fetchall()]

    return memories

@traceable_run("shared_memory_revoke", "tool")
def revoke_shared_memory(
        user_id:str,
        memory_id: str
        ):

    validate_user(user_id)
    updated_at = datetime.now(timezone.utc).isoformat()

    with memory_db() as connection:
        connection.execute("BEGIN IMMEDIATE")

        memory = connection.execute(
            """
            SELECT *
            FROM memories
            WHERE memory_id = ?
            AND scope = 'shared'
            """,
            (memory_id,)
        ).fetchone()

        if memory is None:
            raise ValueError("Shared memory not found")
        if memory["user_id"] != user_id:
            raise PermissionError("Only the memory owner can revoke sharing")

        # only active memories can be revoked
        if memory["status"] != "active":
            raise ValueError("Only active memories can be revoked")

        connection.execute(
            """
            UPDATE memories
            SET status = 'revoked',
                updated_at = ?
            WHERE memory_id = ?
            """,
            (updated_at,memory_id)
        )
    return "revoked"

@traceable_run("shared_memory_correct", "tool")
def correct_shared_memory(
        user_id: str,
        memory_id : str,
        new_text : str
    ):

    validate_user(user_id)

    if not new_text.strip():
        raise ValueError("Corrected Memory cannot be empty")

    new_memory_id = str(uuid4())
    created_at = datetime.now(timezone.utc).isoformat()

    with memory_db() as connection:
        connection.execute("BEGIN IMMEDIATE")

        memory = connection.execute(
            """
            SELECT *
            FROM memories
            WHERE memory_id = ?
            AND scope = 'shared'
            """,
            (memory_id,)
        ).fetchone()

        if memory is None:
            raise ValueError("Shared memory not found")

        if memory["user_id"] != user_id:
            raise PermissionError("Only the memory owner can correct shared memory")

        if memory["status"] not in {"active","stale"}:
            raise ValueError("Only active or stale shared memories can be corrected")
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
                created_at,
                scope,
                created_by,
                approved_by,
                approved_at,
                updated_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                new_memory_id,
                user_id,
                memory["type"],
                memory["category"],
                new_text,
                "pending",
                None,
                created_at,
                "shared",
                "human",
                None,
                None,
                created_at
            )
        )

        # Supersede the incorrect memory
        connection.execute(
            """
            UPDATE memories
            SET status = 'superseded',
                superseded_by = ?,
                updated_at = ?
            WHERE memory_id = ?
            """,
            (
                new_memory_id,
                created_at,
                memory_id
            )
        )
    return new_memory_id

@traceable_run("shared_memory_stale", "tool")
def mark_shared_memory_stale(
        user_id: str,
        memory_id :str
        ):

    validate_user(user_id)

    updated_at = datetime.now(timezone.utc).isoformat()

    with memory_db() as connection:
        connection.execute("BEGIN IMMEDIATE")
        memory =connection.execute(
            """
            SELECT *
            FROM memories
            WHERE memory_id = ?
            AND scope = 'shared'
            """,
            (memory_id,)
        ).fetchone()

        if memory is None:
            raise ValueError("Shared memory not found")

        if memory["user_id"] != user_id:
            raise PermissionError("Only the memory owner can mark it as stale")

        if memory["status"] != "active":
            raise ValueError("Only active shared memories can be marked as stale")

        connection.execute(
            """
            UPDATE memories
            SET status = 'stale',
                updated_at = ?
            where memory_id = ?
            """,
            (updated_at,memory_id)
        )
    return "stale"

@traceable_run("handoff_create", "tool")
def record_handoff(
    task_id: str,
    from_agent: str,
    to_agent: str,
    handoff_summary: str
):

    validate_agent(from_agent)
    validate_agent(to_agent)

    if from_agent == to_agent:
        raise ValueError(
            "Sending and receiving agents must be different"
        )

    if not task_id.strip():
        raise ValueError("Task ID cannot be empty")

    if not handoff_summary.strip():
        raise ValueError("Handoff summary cannot be empty")

    handoff_id = str(uuid4())

    with memory_db() as conn:

        conn.execute(
            """
            INSERT INTO agent_handoffs (
                handoff_id,
                task_id,
                from_agent,
                to_agent,
                handoff_summary,
                status
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                handoff_id,
                task_id,
                from_agent,
                to_agent,
                handoff_summary,
                "pending"
            )
        )

    return handoff_id

@traceable_run("handoff_status_update", "tool")
def update_handoff_status(
    handoff_id: str,
    agent_name: str,
    new_status: str
):

    validate_agent(agent_name)

    allowed_transitions = {
        "pending": {"in_progress", "failed"},
        "in_progress": {"completed", "failed"},
        "completed": set(),
        "failed": set()
    }

    if new_status not in allowed_transitions:
        raise ValueError("Invalid handoff status")

    with memory_db() as conn:

        conn.execute("BEGIN IMMEDIATE")

        record = conn.execute(
            """
            SELECT *
            FROM agent_handoffs
            WHERE handoff_id = ?
            """,
            (handoff_id,)
        ).fetchone()

        if record is None:
            raise ValueError("Handoff not found")

        if record["to_agent"] != agent_name:
            raise PermissionError(
                "Only the receiving agent can update "
                "the handoff status"
            )

        current_status = record["status"]

        if new_status not in allowed_transitions.get(
            current_status, set()
        ):
            raise ValueError(
                f"Invalid status transition: "
                f"{current_status} -> {new_status}"
            )

        conn.execute(
            """
            UPDATE agent_handoffs
            SET status = ?
            WHERE handoff_id = ?
            """,
            (new_status, handoff_id)
        )

    print(
        f"[Agent Handoff] {handoff_id}: "
        f"{current_status} -> {new_status}"
    )

    return new_status


if __name__ == "__main__":
    initialize_database()
    register_demo_user()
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