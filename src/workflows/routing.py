from .states import ResearchState

def route_after_approval(state: ResearchState):

    if state.get("error"):
        return "end"

    if not is_release_eligible(state):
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



def fact_check_passed(state: ResearchState) -> bool:

    report = state.get("fact_check_report")

    if not isinstance(report, dict):
        return False

    if report.get("pass") is not True:
        return False

    if report.get("coverage_complete") is not True:
        return False

    claims = report.get("claims")

    if not isinstance(claims, list) or not claims:
        return False

    if not all(
        isinstance(claim, dict)
        and claim.get("verdict") == "SUPPORTED"
        and isinstance(claim.get("sources"), list)
        and bool(claim["sources"])
        for claim in claims
    ):
        return False

    if report.get("total_claims") != len(claims):
        return False

    if report.get("supported") != len(claims):
        return False

    if report.get("contradicted") != 0:
        return False

    if report.get("unverifiable") != 0:
        return False

    return True

def is_release_eligible(state: ResearchState) -> bool:

    if state.get("error"):
        return False

    if state.get("release_eligible") is not True:
        return False

    deterministic = state.get("deterministic_evaluation")

    if not isinstance(deterministic, dict):
        return False

    if deterministic.get("pass") is not True:
        return False

    if state.get("release_gate_decision") != "APPROVED":
        return False

    gate_checks = state.get("release_gate_checks")

    if not isinstance(gate_checks, dict) or not gate_checks:
        return False

    if not all(value is True for value in gate_checks.values()):
        return False

    if state.get("release_gate_failed_rules") != []:
        return False

    if not fact_check_passed(state):
        return False

    assessment = state.get("goal_assessment")

    if not isinstance(assessment, dict):
        return False

    if assessment.get("goal_met") is not True:
        return False

    return True


def route_after_goal_evaluation(state: ResearchState):

    if is_release_eligible(state):
        return "continue"

    return "end"
