from .states import ResearchState
from src.memory.memory import validate_user,add_memory
def route_after_approval(state: ResearchState):

    if state.get("error"):
        return "end"

    if state.get("approval_status") == "approved":
        return "save_outline"

    return "end"



# ==========================================
# CONDITIONAL ROUTING FUNCTIONS
# ==========================================

def route_after_node(state: ResearchState):

    if state.get("error"):
        return "end"

    return "continue"


def route_after_retrieval(state: ResearchState):

    if state.get("error"):
        return "end"

    if not state.get("retrieved_papers"):
        return "end"

    return "continue"


def route_after_selection(state: ResearchState):

    if state.get("error"):
        return "end"

    if not state.get("selected_papers"):
        return "end"

    return "continue"


def route_after_sharing_approval(state: ResearchState):

    if state.get("error"):
        return "end"

    if state.get("sharing_approval_status") in {
        "approved",
        "rejected"
    }:
        return "continue"

    return "end"


def route_after_synthesis_node(state: ResearchState):

    if state.get("error"):
        return "finalize_handoff"

    return "continue"


def route_after_handoff_finalization(state: ResearchState):

    if state.get("error"):
        return "end"

    if not state.get("synthesis_output", "").strip():
        return "end"

    return "continue"
