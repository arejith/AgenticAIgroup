from .states import ResearchState

from src.memory.memory import validate_user
from src.memory.artifacts import save_research_artifact


def save_outline_node(state: ResearchState):

    # 1. Check upstream errors

    if state.get("error"):

        return {
            "saved_memory_id": "",
            "workflow_status": "failed",
            "error": state["error"]
        }

    # 2. Retrieve required information

    user_id = state.get("user_id", "")
    approval_status = state.get("approval_status")
    draft_outline = state.get("draft_outline", "")

    task_id = state.get("task_id", "")
    research_topic = state.get("research_topic", "")

    try:

        # 3. Validate human approval

        if approval_status != "approved":

            raise PermissionError(
                "Final outline has not been approved"
            )

        # 4. Validate user

        if not user_id.strip():

            raise ValueError("User ID unavailable")

        validate_user(user_id)

        # 5. Validate outline

        if not draft_outline.strip():

            raise ValueError("Research outline unavailable")

        # 6. Save approved research to artifact repository

        artifact_id = save_research_artifact(
            user_id=user_id,
            task_id=task_id,
            research_topic=research_topic,
            content=draft_outline,
            approval_status=approval_status,
            actor="persistence_workflow"
        )

        print("[Persistence] Research outline saved")
        print(f"Artifact ID: {artifact_id}")

        return {
            "saved_memory_id": artifact_id,
            "workflow_status": "completed",
            "error": None
        }

    except Exception as e:

        return {
            "saved_memory_id": "",
            "workflow_status": "failed",
            "error": (
                f"Outline persistence failed: "
                f"{type(e).__name__}: {e}"
            )
        }