from .states import ResearchState
from uuid import uuid4
import json
from src.memory.memory import record_handoff, update_handoff_status



def agent_handoff_node(state: ResearchState):

    if state.get("error"):
        return {
            "error": state["error"]
        }

    extracted_papers = state.get("extracted_papers", [])
    sharing_status = state.get("sharing_approval_status")
    task_id = state.get("task_id") or str(uuid4())

    if not extracted_papers:
        return {
            "error": "No extracted evidence available for handoff"
        }

    if sharing_status not in ("approved", "rejected"):
        return {
            "error": "Sharing approval decision unavailable"
        }

    try:

        handoff_summary = {
            "task": "Synthesize research evidence",
            "paper_count": len(extracted_papers),
            "sharing_approval_status": sharing_status,
            "next_action": "Retrieve authorized memory and synthesize evidence"
        }

        if sharing_status == "approved":

            memory_id = state.get("proposed_memory_id")

            if not memory_id:
                raise ValueError("Approved memory ID unavailable")

            handoff_summary["shared_memory_id"] = memory_id

        handoff_id = record_handoff(
            task_id=task_id,
            from_agent="research_agent",
            to_agent="synthesis_agent",
            handoff_summary=json.dumps(handoff_summary)
        )

        print("[Agent Handoff] Research Agent -> Synthesis Agent")
        print(f"Task ID: {task_id}")
        print(f"Handoff ID: {handoff_id}")
        print(f"Papers: {len(extracted_papers)}")
        print(f"Sharing status: {sharing_status}")

        return {
            "task_id": task_id,
            "handoff_id": handoff_id,
            "error": None
        }

    except Exception as e:

        return {
            "error": (
                f"Agent handoff failed: "
                f"{type(e).__name__}: {e}"
            )
        }    

def accept_handoff_node(state: ResearchState):

    if state.get("error"):
        return {
            "error": state["error"]
        }

    handoff_id = state.get("handoff_id")

    if not handoff_id:
        return {
            "error": "Handoff ID unavailable"
        }

    try:

        update_handoff_status(
            handoff_id=handoff_id,
            agent_name="synthesis_agent",
            new_status="in_progress"
        )

        print("[Synthesis Agent] Handoff accepted")
        print(f"Handoff ID: {handoff_id}")
        print("Status: in_progress")

        return {
            "error": None
        }

    except Exception as e:

        return {
            "error": (
                f"Handoff acceptance failed: "
                f"{type(e).__name__}: {e}"
            )
        }


def finalize_handoff_node(state: ResearchState):

    handoff_id = state.get("handoff_id")
    synthesis_output = state.get("synthesis_output", "")
    existing_error = state.get("error")

    if not handoff_id:

        return {
            "error": existing_error or "Handoff ID unavailable"
        }

    # 1. Determine the final handoff status

    if existing_error:

        final_status = "failed"

    elif not synthesis_output.strip():

        final_status = "failed"

        existing_error = "Literature synthesis unavailable"

    else:

        final_status = "completed"

    try:

        # 2. Update the persistent handoff record

        update_handoff_status(
            handoff_id=handoff_id,
            agent_name="synthesis_agent",
            new_status=final_status
        )

        print("[Synthesis Agent] Handoff finalized")
        print(f"Handoff ID: {handoff_id}")
        print(f"Status: {final_status}")

        return {
            "error": existing_error
        }

    except Exception as e:

        finalization_error = (
            f"Handoff finalization failed: "
            f"{type(e).__name__}: {e}"
        )

        if existing_error:

            finalization_error = (
                f"{existing_error} | {finalization_error}"
            )

        return {
            "error": finalization_error
        }
