# This file is used to generate the graph

from langgraph.graph import StateGraph,START,END
from langgraph.types import interrupt, Command
from langgraph.checkpoint.memory import InMemorySaver
from .states import ResearchState , ExtractionSchema
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv
from ..memory.memory import get_memory,add_memory
from pathlib import Path
import os

workflow_img_path = "research_workflow.png"

load_dotenv()
if not os.getenv("GOOGLE_API_KEY"):
    raise RuntimeError("GOOGLE_API_KEY not found in .env")

llm = ChatGoogleGenerativeAI(
    model=os.getenv("GEMINI_MODEL"),
)

structured_llm = llm.with_structured_output(ExtractionSchema)

def ingest_node(state: ResearchState):
    paper_text = state.get("paper_text","")

    if not paper_text.strip():
        return{
            "normalized_text":"",
            "error":"The research paper text was empty"
        }

    normalized_text = " ".join(paper_text.split())
    return {
        "normalized_text": normalized_text,
        "error": None
    }

def route_after_ingest(state:ResearchState):
    error = state["error"]
    if error:
        return "end"
    return "extract"

def extraction_node(state:ResearchState):
    normalized_text = state.get("normalized_text","")

    if not normalized_text.strip():
        return{
            "extracted_data":{},
            "error": "Normalized text is not available after extraction"
        }

    prompt = f"""
        You are a research paper information extraction assistant.

        Extract information explicitly supported by the research paper.

        Rules:
        - Do not invent authors, datasets, results, or citations.
        - If information is missing, use null or an empty list.
        - Keep the extracted information faithful to the paper.

        Research paper:
        {normalized_text}
        """
    try:
        result = structured_llm.invoke(prompt)
        return{"extracted_data": result.model_dump(),
               "error": None}
    except Exception as e:
        return{
            "extracted_data":{},
            "error":" llm extraction failed"
        }

def retrieve_memory_node(state: ResearchState):
    user_id = state["user_id"]
    memories = get_memory(user_id=user_id)

    preferences = {}

    for memory in memories:
        preferences[memory["category"]] = memory["text"]

    return{
        "user_preferences":preferences
    }


def draft_outline_node(state: ResearchState):
    extracted_data = state.get("extracted_data", {})
    user_preferences = state.get("user_preferences", {})

    prompt = f"""
    You are an academic research assistant.

    Create a structured research paper outline using
    the extracted information below.

    Extracted research information:
    {extracted_data}

    User preferences:
    {user_preferences}

    Instructions:
    - Organize the outline into logical academic sections.
    - Use the extracted findings and methodology.
    - Respect the user's research preferences.
    - Follow the preferred citation style if provided.
    - Do not invent citations, experiments, or results.
    - Identify missing information instead of guessing.
    """

    try:
        response = llm.invoke(prompt)

        return {
            "draft_outline": response.text,
            "error": None
        }

    except Exception as e:
        return {
            "draft_outline": "",
            "error": f"Outline generation failed: {e}"
        }

def human_approval_node(state:ResearchState):
    decision = interrupt({
        "message":"This is generate outline for the paper",
        "Draft_outline":state["draft_outline"],
        "options": ["approve","reject"]
    }
    )

    if decision == "approve":
        return {"approval_status":"approved"}

    return {"approval_status":"rejected"}

def route_after_approval(state:ResearchState):
    status = state["approval_status"]
    if status == "approved":
        return "save"
    return "end"

def save_outline_node(state: ResearchState):
    try:
        user_id = state["user_id"]
    except Exception as e:
        print(f"Issue fetching with user id on {__name__} ")

    try:
        outline = state["user_id"]
    except Exception as e:
        print(f"Issue fetching outline on {__name__} ")

    memory_id = add_memory(
        user_id= user_id,
        category= "approved research paper",
        text= outline
    )

    return{
        "saved_memory_id":memory_id
    }
builder = StateGraph(ResearchState)

builder.add_node("ingest",ingest_node)
builder.add_node("extract",extraction_node)
builder.add_node("retrieve_memory",retrieve_memory_node)
builder.add_node("draft_outline",draft_outline_node)
builder.add_node("human_approval",human_approval_node)
builder.add_node("save_outline",save_outline_node)


builder.add_edge(START,"ingest")
builder.add_conditional_edges(
    "ingest",
    route_after_ingest,
    {
        "extract":"extract",
        "end": END
    }   
)
builder.add_edge("extract","retrieve_memory")
builder.add_edge("retrieve_memory", "draft_outline")
builder.add_edge("draft_outline","human_approval")
builder.add_conditional_edges("human_approval", 
                              route_after_approval,
                              {
                                  "end":END,
                                  "save":"save_outline"
                              })
builder.add_edge("save_outline",END) 


checkpointer = InMemorySaver()
app = builder.compile(checkpointer=checkpointer)

graph_image = app.get_graph().draw_mermaid_png()
output_path = Path(workflow_img_path)
output_path.write_bytes(graph_image)


if __name__ == "__main__":

    config = {
        "configurable":{
            "thread_id":"reasearch_thread_001"
        }
    }
    result = app.invoke({
        "user_id": "student_01",
        "paper_text": """
        Title: Agentic AI for Research Assistance
        Authors: Alice Smith and Bob Johnson
        Year: 2025

        This paper proposes a LangGraph-based research
        assistant using large language models.

        Methodology: A multi-step agent workflow.

        Dataset: 100 research papers.

        Findings: The system improved extraction
        accuracy in the reported experiments.
        """
    },
    config=config)

    print("Extracted Data:")
    print(result.get("extracted_data"))

    print("Error:", result.get("error"))
    print("User preferences:", result.get("user_preferences"))
    print("\nGenerated Outline:")
    print(result.get("draft_outline"))

    print("\n"+"#"*30+"\n")

    print(app.get_state(config))

    human_input= str(input("/n---- The draft is good: press 1 ----/n else press 2 "))
    if human_input not in {"1", "2"}:
        print("Invalid decision. Workflow remains paused.")
    else:
        if human_input == "1":
            decision = "approve"
        else:
            decision = "reject"

        final_result = app.invoke(
            Command(resume = decision),
            config = config 
            )

        print(final_result["approval_status"])        
