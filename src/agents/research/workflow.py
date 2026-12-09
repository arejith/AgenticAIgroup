from langgraph.graph import START, END, StateGraph
from src.workflows.states import ResearchState
from pathlib import Path

from .nodes import (
    research_planning_node,
    paper_retrieval_node,
    paper_evaluation_node,
    paper_selection_node,
    extraction_node
)

from ...workflows.routing import (
    route_after_node,
    route_after_retrieval,
    route_after_selection
)



#################################################
builder = StateGraph(ResearchState)
# Research nodes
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

# Research edges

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

builder.add_edge(
    "extract",
    END
)

research_app = builder.compile()
if __name__ == "__main__":
    research_app.get_graph().draw_mermaid_png(output_file_path=str(Path(__file__).resolve().parent / "research_graph.png"))