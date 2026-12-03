from a2a.types import AgentCard,AgentCapabilities,AgentSkill

RESEARCH_URL = "http://127.0.0.1:8002/"
SYNTHESIS_URL = "http://127.0.0.1:8003/"

research_card = AgentCard(
    name = "Academic Research Agent",
    description= (
        "Plans acadamic research, retrives paper through MCP,"
        " Evaluvates the relevance and extracts research evidence"
    ),
    url = RESEARCH_URL,
    version= "1.0.0",

    default_input_modes=["text/plain"],
    default_output_modes=["text/plain"],

    capabilities= AgentCapabilities (
        streaming= False
    ),

    skills= [ AgentSkill(
        id = "academic research",
        name = "Academic research",

        description= (
            "Generate search queries, retrieve academic papers, "
            "evaluate relevance and extract research findings"

        ),
        tags = ['research', 'arxiv', 'paper retrieval', 'extraction'],

        examples= [
            "Find relevant research on Agentic AI",
            "Find papers on Human protein reconstruction",
        ]

    )

    ]
)

synthesis_card = AgentCard(
    name="Academic Synthesis Agent",

    description=(
        "Evaluates research evidence, synthesizes literature "
        "and generates academic research outlines."
    ),

    url=SYNTHESIS_URL,
    version="1.0.0",

    default_input_modes=["text/plain"],
    default_output_modes=["text/plain"],

    capabilities=AgentCapabilities(
        streaming=False
    ),

    skills=[
        AgentSkill(
            id="academic_synthesis",
            name="Academic Literature Synthesis",

            description=(
                "Combine extracted research findings and permitted "
                "shared evidence to generate a research outline."
            ),

            tags=[
                "synthesis",
                "literature_review",
                "shared_memory",
                "outline_generation"
            ],

            examples=[
                "Generate a research outline using extracted papers."
            ]
        )
    ]
)