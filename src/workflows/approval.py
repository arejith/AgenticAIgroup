from langgraph.types import interrupt
from src.workflows.states import ResearchState
from src.memory.memory import decide_shared_memory
from src.observability import add_trace_metadata
from src.workflows.routing import is_release_eligible


def human_approval_node(state: ResearchState):

    if state.get("error"):
        return {
            "approval_status": "failed",
            "error": state["error"]
        }
    if not is_release_eligible(state):

        add_trace_metadata({
            "approval_type": "final_outline",
            "decision": "blocked",
            "reason": "release_not_eligible"
        })

        print("[Human Approval] Blocked by release policy")

        return {
            "approval_status": "failed",
            "release_eligible": False,
            "workflow_status": "failed",
            "error": "Research outline is not eligible for approval"
        }


    draft_outline = state.get("draft_outline", "")

    if not draft_outline.strip():

        return {
            "approval_status": "failed",
            "error": "Research outline unavailable"
        }

    # 1. Request human approval

    decision = interrupt({
        "approval_type": "final_outline",
        "message": (
            "Do you approve this research outline "
            "for saving to your private memory?"
        ),
        "allowed_decisions": [
            "approved",
            "rejected"
        ]
    })

    # 2. Validate human response

    if not isinstance(decision, str):

        return {
            "approval_status": "failed",
            "error": "Invalid approval response type"
        }

    decision = decision.strip().lower()

    if decision not in {"approved", "rejected"}:

        return {
            "approval_status": "failed",
            "error": "Invalid approval decision"
        }

    add_trace_metadata(
        {

        "approval_type": "final_outline",
           "decision": decision,
            "actor": "human"
        }
    )
    print(f"[Human Approval] Final outline: {decision}")

    return {
        "approval_status": decision,
        "error": None
    }

def shared_memory_approval_node(state: ResearchState):

    if state.get("error"):
        return {
            "error": state["error"]
        }

    user_id = state.get("user_id")
    memory_id = state.get("proposed_memory_id")
    memory_content = state.get("proposed_memory_content")

    if not user_id or not memory_id or not memory_content:
        return {
            "error": "Shared memory proposal information missing"
        }

    decision = interrupt({
        "approval_type": "shared_memory",
        "message": (
            "Do you approve sharing the following "
            "research evidence with authorized agents "
            "and other registered users?"
        ),
       # "content": memory_content,
        "options": ["approve", "reject"]    
    })

    if decision not in ("approve", "reject"):
        return {
            "error": "Invalid sharing approval decision"
        }

    approval_status = (
        "approved" if decision == "approve"
        else "rejected"
    )

    try:

        decide_shared_memory(
            user_id=user_id,
            memory_id=memory_id,
            decision=approval_status
        )

        add_trace_metadata({
            "approval_type": "shared_memory",
            "decision": approval_status,
            "actor": "human",
            "decision_applied": True
        })
        print(
            f"[Shared Memory Approval] "
            f"Memory ID: {memory_id}"
        )

        print(
            f"[Shared Memory Approval] "
            f"Decision: {approval_status}"
        )

        return {
            "sharing_approval_status": approval_status,
            "error": None
        }

    except Exception as e:

        return {
            "error": (
                f"Shared memory approval failed: "
                f"{type(e).__name__}: {e}"
            )
        }