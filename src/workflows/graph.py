# This file is used to generate the graph
from pathlib import Path

from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver

from .states import ResearchState


# ==========================================
# RESEARCH AGENT
# ==========================================

from ..agents.research.nodes import (
    research_planning_node,
    paper_retrieval_node,
    paper_evaluation_node,
    paper_selection_node,
    extraction_node,
    shared_memory_proposal_node
)


# ==========================================
# SYNTHESIS AGENT
# ==========================================

from ..agents.synthesis.nodes import (
    retrieve_memory_node,
    shared_evidence_evaluation_node,
    literature_synthesis_node,
    draft_outline_node
)


# ==========================================
# HUMAN APPROVAL
# ==========================================

from .approval import (
    shared_memory_approval_node,
    human_approval_node
)


# ==========================================
# AGENT HANDOFF
# ==========================================

from .handoff import (
    agent_handoff_node,
    accept_handoff_node,
    finalize_handoff_node
)


# ==========================================
# WORKFLOW ROUTING
# ==========================================

from .routing import (
    route_after_node,
    route_after_retrieval,
    route_after_selection,
    route_after_sharing_approval,
    route_after_synthesis_node,
    route_after_handoff_finalization,
    route_after_approval
)


# ==========================================
# PERSISTENCE
# ==========================================

from .persistence import save_outline_node


# ==========================================
# WORKFLOW CONFIGURATION
# ==========================================

workflow_img_path = "research_workflow2.png"


# ==========================================
# GRAPH INITIALIZATION
# ==========================================

builder = StateGraph(ResearchState)


# ==========================================
# RESEARCH AGENT NODES
# ==========================================

builder.add_node(
    "research_planning",
    research_planning_node
)

builder.add_node(
    "paper_retrieval",
    paper_retrieval_node
)

builder.add_node(
    "paper_evaluation",
    paper_evaluation_node
)

builder.add_node(
    "paper_selection",
    paper_selection_node
)

builder.add_node(
    "extract",
    extraction_node
)

builder.add_node(
    "shared_memory_proposal",
    shared_memory_proposal_node
)

builder.add_node(
    "shared_memory_approval",
    shared_memory_approval_node
)


# ==========================================
# AGENT COLLABORATION NODES
# ==========================================

builder.add_node(
    "agent_handoff",
    agent_handoff_node
)

builder.add_node(
    "accept_handoff",
    accept_handoff_node
)


# ==========================================
# SYNTHESIS AGENT NODES
# ==========================================

builder.add_node(
    "retrieve_memory",
    retrieve_memory_node
)

builder.add_node(
    "shared_evidence_evaluation",
    shared_evidence_evaluation_node
)

builder.add_node(
    "literature_synthesis",
    literature_synthesis_node
)

builder.add_node(
    "finalize_handoff",
    finalize_handoff_node
)

builder.add_node(
    "draft_outline",
    draft_outline_node
)


# ==========================================
# FINAL APPROVAL AND PERSISTENCE NODES
# ==========================================

builder.add_node(
    "human_approval",
    human_approval_node
)

builder.add_node(
    "save_outline",
    save_outline_node
)


# ==========================================
# RESEARCH AGENT EDGES
# ==========================================

builder.add_edge(
    START,
    "research_planning"
)

builder.add_conditional_edges(
    "research_planning",
    route_after_node,
    {
        "continue": "paper_retrieval",
        "end": END
    }
)

builder.add_conditional_edges(
    "paper_retrieval",
    route_after_retrieval,
    {
        "continue": "paper_evaluation",
        "end": END
    }
)

builder.add_conditional_edges(
    "paper_evaluation",
    route_after_node,
    {
        "continue": "paper_selection",
        "end": END
    }
)

builder.add_conditional_edges(
    "paper_selection",
    route_after_selection,
    {
        "continue": "extract",
        "end": END
    }
)

builder.add_conditional_edges(
    "extract",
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


# ==========================================
# AGENT COLLABORATION EDGES
# ==========================================

builder.add_conditional_edges(
    "agent_handoff",
    route_after_node,
    {
        "continue": "accept_handoff",
        "end": END
    }
)

builder.add_conditional_edges(
    "accept_handoff",
    route_after_node,
    {
        "continue": "retrieve_memory",
        "end": END
    }
)


# ==========================================
# SYNTHESIS AGENT EDGES
# ==========================================

builder.add_conditional_edges(
    "retrieve_memory",
    route_after_synthesis_node,
    {
        "continue": "shared_evidence_evaluation",
        "finalize_handoff": "finalize_handoff"
    }
)

builder.add_conditional_edges(
    "shared_evidence_evaluation",
    route_after_synthesis_node,
    {
        "continue": "literature_synthesis",
        "finalize_handoff": "finalize_handoff"
    }
)

builder.add_edge(
    "literature_synthesis",
    "finalize_handoff"
)

builder.add_conditional_edges(
    "finalize_handoff",
    route_after_handoff_finalization,
    {
        "continue": "draft_outline",
        "end": END
    }
)

builder.add_conditional_edges(
    "draft_outline",
    route_after_node,
    {
        "continue": "human_approval",
        "end": END
    }
)


# ==========================================
# FINAL APPROVAL AND PERSISTENCE EDGES
# ==========================================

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

app = builder.compile(
    checkpointer=checkpointer
)

if __name__ == "__main__":

    graph_image = app.get_graph().draw_mermaid_png()

    output_path = Path(workflow_img_path)

    output_path.write_bytes(graph_image)

    print(f"Workflow diagram saved to: {output_path.resolve()}")