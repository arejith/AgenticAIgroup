from uuid import uuid4
from datetime import datetime, timezone

from .memory import memory_db, validate_user


def save_research_artifact(
    user_id: str,
    task_id: str,
    research_topic: str,
    content: str,
    approval_status: str,
    actor: str
):

    validate_user(user_id)

    # Only the persistence workflow can save artifacts
    if actor != "persistence_workflow":
        raise PermissionError(
            "Unauthorized artifact creation"
        )

    # Human approval is mandatory
    if approval_status != "approved":
        raise PermissionError(
            "Research outline must be approved"
        )

    if not task_id.strip():
        raise ValueError("Task ID cannot be empty")

    if not research_topic.strip():
        raise ValueError("Research topic cannot be empty")

    if not content.strip():
        raise ValueError("Research content cannot be empty")

    artifact_id = str(uuid4())

    approved_at = datetime.now(timezone.utc).isoformat()

    with memory_db() as connection:

        connection.execute(
            """
            INSERT INTO research_artifacts (
                artifact_id,
                user_id,
                task_id,
                research_topic,
                content,
                approved_by,
                approved_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                artifact_id,
                user_id,
                task_id,
                research_topic,
                content,
                user_id,
                approved_at
            )
        )

    print(f"[ARTIFACT] Research saved: {artifact_id}")

    return artifact_id


def get_research_artifacts(
    user_id: str,
    actor: str,
    target_user_id: str | None = None
):

    validate_user(user_id)

    # Agents are not permitted to retrieve artifacts
    if actor != "human":
        raise PermissionError(
            "Only human users can retrieve research artifacts"
        )

    if target_user_id is None:
        target_user_id = user_id

    # Prevent cross-user access
    if target_user_id != user_id:
        raise PermissionError(
            "Cannot access another user's research artifacts"
        )

    with memory_db() as connection:

        cursor = connection.execute(
            """
            SELECT *
            FROM research_artifacts
            WHERE user_id = ?
            ORDER BY approved_at DESC
            """,
            (user_id,)
        )

        artifacts = [
            dict(row)
            for row in cursor.fetchall()
        ]

    return artifacts