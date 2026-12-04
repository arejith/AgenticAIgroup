from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver

from ...workflows.states import ResearchState

from .nodes import (
    delegate_research_node,
    delegate_synthesis_node
)

from ..research.nodes import shared_memory_proposal_node

from src.workflows.approval import (
    shared_memory_approval_node,
    human_approval_node
)

from src.workflows.handoff import agent_handoff_node

from src.workflows.persistence import save_outline_node

from src.workflows.routing import (
    route_after_node,
    route_after_sharing_approval,
    route_after_approval
)

from src.config import llm

from src.workflows.evaluation import (
    deterministic_evaluation_node,
    llm_goal_evaluation_node
)

from src.workflows.release_gate import (
    symbolic_release_gate_node
)

from src.workflows.routing import (
    route_after_node,
    route_after_sharing_approval,
    route_after_approval,
    route_after_goal_evaluation
)



def goal_evaluation_node(state: ResearchState):

    return llm_goal_evaluation_node(
        state,
        llm
    )


builder = StateGraph(ResearchState)


# ==========================================
# COORDINATOR NODES
# ==========================================

builder.add_node(
    "delegate_research",
    delegate_research_node
)

builder.add_node(
    "shared_memory_proposal",
    shared_memory_proposal_node
)

builder.add_node(
    "shared_memory_approval",
    shared_memory_approval_node
)

builder.add_node(
    "agent_handoff",
    agent_handoff_node
)

builder.add_node(
    "delegate_synthesis",
    delegate_synthesis_node
)

builder.add_node(
    "deterministic_evaluation",
    deterministic_evaluation_node
)

builder.add_node(
    "symbolic_release_gate",
    symbolic_release_gate_node
)

builder.add_node(
    "llm_goal_evaluation",
    goal_evaluation_node
)


builder.add_node(
    "human_approval",
    human_approval_node
)

builder.add_node(
    "save_outline",
    save_outline_node
)


# ==========================================
# COORDINATOR EDGES
# ==========================================

builder.add_edge(
    START,
    "delegate_research"
)

builder.add_conditional_edges(
    "delegate_research",
    route_after_node,
    {
        "continue": "shared_memory_proposal",
        "end": END
    }
)

builder.add_conditional_edges(
    "shared_memory_proposal",
    route_after_node,
    {
        "continue": "shared_memory_approval",
        "end": END
    }
)

builder.add_conditional_edges(
    "shared_memory_approval",
    route_after_sharing_approval,
    {
        "continue": "agent_handoff",
        "end": END
    }
)

builder.add_conditional_edges(
    "agent_handoff",
    route_after_node,
    {
        "continue": "delegate_synthesis",
        "end": END
    }
)

builder.add_conditional_edges(
    "delegate_synthesis",
    route_after_node,
    {
        "continue": "deterministic_evaluation",
        "end": END
    }
)


builder.add_conditional_edges(
    "deterministic_evaluation",
    route_after_node,
    {
        "continue": "symbolic_release_gate",
        "end": END
    }
)


builder.add_conditional_edges(
    "symbolic_release_gate",
    route_after_node,
    {
        "continue": "llm_goal_evaluation",
        "end": END
    }
)


builder.add_conditional_edges(
    "llm_goal_evaluation",
    route_after_goal_evaluation,
    {
        "continue": "human_approval",
        "end": END
    }
)

builder.add_conditional_edges(
    "human_approval",
    route_after_approval,
    {
        "save_outline": "save_outline",
        "end": END
    }
)

builder.add_edge(
    "save_outline",
    END
)


# ==========================================
# CHECKPOINTING AND COMPILATION
# ==========================================

checkpointer = InMemorySaver()

coordinator_app = builder.compile(
    checkpointer=checkpointer
)