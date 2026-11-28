from pydantic import Field,BaseModel
from typing import TypedDict

class ResearchPlanSchema(BaseModel):
    search_queries: list[str] = Field(
        min_length=1,
        max_length=3,
        description=(
            "Targeted academic search queries relevant "
            "to the user's research topic. Each query "
            "should focus on a distinct aspect of the topic."
        )
    )

class PaperEvaluationSchema(BaseModel):
    relevance_score : float = Field(
        ge= 0.0,
        le= 1.0,
        description= ("Relevance of the research paper to the original"
               " research topic, between 0 and 1 "
        )
    )

    reason : str = Field(
        min_length= 1,
        description=(
            "Explaination why this paper is relevant"
            "or irrelevant to the research topic"
            "based of title and abstract"
        )
    )

class ExtractionSchema(BaseModel):
    title: str | None = Field(
        default = None,
        description = "Title of the research paper"
    )

    authors: list[str] = Field(
        default_factory = list,
        description = "The name of the authors strictly from the paper",
    )

    year: int| None = Field(
        default = None,
        description = "The year of the paper published"
    )

    domain: str| None = Field(
        default = None,
        description ="The domain in which the paper belongs to"
    )

    methodology: str | None = Field(
        default = None,
        description = "The methodology or the domain from the paper"
    )

    datasets : list[str] | None = Field (
        default_factory= list,
        description = "The dataset that is explicitly used in the paper"
    )

    metrics : list[str] = Field (
        default_factory = list,
        description ="Different metrics thats explicity used"
    )

    findings : list[str] = Field(
        default_factory = list,
        description = "Explicit findings from the paper"
    )

    limitations : list [str] = Field(
        default_factory = list,
        description = "Limitations explicity from the paper"
    )


class ResearchState (TypedDict,total=False):
    # user and task information
    user_id: str
    task_id: str
    input_type: str

    # Research Input 
    research_topic : str
    paper_text: str
    normalized_text: str

    # Reasearch planning 
    search_queries : list[str]
    # Academic paper retrieval
    retrieved_papers : list[dict]

    # Research evaluation
    evaluated_papers : list[dict]
    selected_papers : list [dict]

    # Research Evaluation
    extracted_data: dict
    extracted_papers: list[dict]

    # private memory 
    user_preferences: dict
    private_memories: list[dict]

    # shared memory
    shared_memories : list[dict]
    proposed_memory_id : str
    proposed_memory_content : str
    sharing_approval_status : str
    shared_memory_count: int
    relevant_shared_papers: list[dict]
    
    # Agent collaboration
    handoff_id : str

    # Literature Synthesis
    synthesis_output: str

    # outline and citation generation
    draft_outline : str

    # human_approval
    approval_status: str

    # workflow status
    workflow_status : str
    error: str|None

    # persistent storage 
    saved_memory_id:str