from pydantic import Field,BaseModel
from typing import TypedDict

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
    user_id: str
    paper_text: str
    normalized_text: str

    extracted_data: str
    user_preferences: str
    draft_outline : str

    approval_status: str
    error: str|None

    saved_memory_id:str