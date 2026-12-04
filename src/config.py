#This python file should be used for loading the config variables and evinroment
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from src.workflows.states import (
    ResearchPlanSchema,ExtractionSchema,PaperEvaluationSchema
)
import os
from pathlib import Path
from dotenv import load_dotenv

def load_environment():
    env_path = Path(__file__).resolve().parent / ".env"
    load_dotenv(env_path)

load_environment()

if not os.getenv("GOOGLE_API_KEY"):
    raise RuntimeError("GOOGLE_API_KEY not found in .env")

llm = ChatGoogleGenerativeAI(
    model=os.getenv("GEMINI_MODEL"),
)

structured_llm = llm.with_structured_output(ExtractionSchema)
planning_llm = llm.with_structured_output(ResearchPlanSchema)
evaluation_llm = llm.with_structured_output(PaperEvaluationSchema)