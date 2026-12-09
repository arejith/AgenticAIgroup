from langgraph.graph import START,END, StateGraph
from src.workflows.states import ResearchState
from pathlib import Path
from .nodes import (
    retrieve_memory_node,
    shared_evidence_evaluation_node,
    literature_synthesis_node,
    draft_outline_node
)

from ...workflows.handoff import (
    accept_handoff_node,
    finalize_handoff_node
)

from ...workflows.routing import (
    route_after_node,
    route_after_synthesis_node,
    route_after_handoff_finalization
)

builder = StateGraph(ResearchState)

builder.add_node("accept_handoff", accept_handoff_node)

builder.add_node("retrieve_memory", retrieve_memory_node)

builder.add_node(
    "shared_evidence_evaluation",
    shared_evidence_evaluation_node
)

builder.add_node(
    "literature_synthesis",
    literature_synthesis_node
)

builder.add_node("finalize_handoff", finalize_handoff_node)

builder.add_node("draft_outline", draft_outline_node)


# Synthesis edges

builder.add_edge(START, "accept_handoff")

builder.add_conditional_edges(
    "accept_handoff",
    route_after_node,
    {
        "continue": "retrieve_memory",
        "end": END
    }
)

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

builder.add_edge("draft_outline", END)

synthesis_app = builder.compile()

if __name__ == "__main__":
    synthesis_app.get_graph().draw_mermaid_png(output_file_path=str(Path(__file__).resolve().parent / "synthesis_graph.png"))