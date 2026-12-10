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

class SupportingEvidence(BaseModel):
    fact: str = Field(
        min_length=1,
        description= " A factual claim supported by the research paper"
    )

    supporting_quote : str = Field(
        min_length= 1,
        description= "Exact supporting fact copied from the given paper or abstact"
    )

    page_number : int | None = Field(
        ge = 1,
        description=(
            "PDF page number from the supplied page markers. "
            "Use None when the evidence comes from the abstract"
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

    supporting_evidence : list[SupportingEvidence] = Field(
        default_factory= list,
        description= (
            "Factual claims from the paper with exact "
        "supporting quotations and PDF page numbers. "
        "Do not invent quotations or page numbers."
        )
    )

    limitations : list [str] = Field(
        default_factory = list,
        description = "Limitations explicity from the paper"
    )


class ResearchState (TypedDict,total=False):
    # user and task information
    user_id: str
    task_id: str

    # Research Input
    research_topic : str
    paper_text: str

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
    citation_sources: list[dict]

    # human_approval
    approval_status: str

    # workflow status
    workflow_status : str
    error: str|None

    # persistent storage
    saved_memory_id:str

    # evaluations
    deterministic_evaluation: dict[str, bool]
    goal_assessment: dict
    fact_check_report : dict
    

    # symbolic checks
    release_gate_decision: str
    release_gate_checks: dict[str, bool]
    release_gate_failed_rules: list[str]
    
    release_eligible: bool

    revision_count: int