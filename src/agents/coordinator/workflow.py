from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver

from ...workflows.states import ResearchState

from .nodes import (
    delegate_research_node,
    delegate_synthesis_node
)

from ..research.nodes import shared_memory_proposal_node

from ...workflows.approval import (
    shared_memory_approval_node,
    human_approval_node
)

from ...workflows.handoff import agent_handoff_node

from ...workflows.persistence import save_outline_node

from ...workflows.routing import (
    route_after_node,
    route_after_sharing_approval,
    route_after_approval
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