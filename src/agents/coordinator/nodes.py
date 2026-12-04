import asyncio
import httpx

from a2a.client import A2ACardResolver

from ...a2a.client import call_agent
from ...workflows.states import ResearchState


AGENT_URLS = [
    "http://127.0.0.1:8002/",
    "http://127.0.0.1:8003/"
]


async def discover_agents():

    agents = {}

    async with httpx.AsyncClient(timeout=10.0) as client:

        for url in AGENT_URLS:

            resolver = A2ACardResolver(
                httpx_client=client,
                base_url=url
            )

            card = await resolver.get_agent_card()

            agents[card.name] = card

            print("[COORDINATOR DISCOVERED]", card.name)

            for skill in card.skills:
                print("[AGENT SKILL]", skill.id)

    return agents


def select_agent(agents, required_skill):

    for card in agents.values():

        for skill in card.skills:

            if skill.id == required_skill:

                print(
                    "[COORDINATOR SELECTED]",
                    card.name
                )

                return card.url

    raise RuntimeError(
        f"No agent found for skill: {required_skill}"
    )

async def delegate_task(state, required_skill):

    agents = await discover_agents()

    agent_url = select_agent(
        agents,
        required_skill
    )

    result = await call_agent(
        agent_url,
        state
    )

    return result

def delegate_research_node(state: ResearchState):

    try:

        result = asyncio.run(
            delegate_task(
                state,
                "academic research"
            )
        )

        if not result.get("extracted_papers"):
            raise RuntimeError("No research evidence extracted")

        return result

    except Exception as exc:

        return {
            "error": str(exc),
            "workflow_status": "failed"
        }

def delegate_synthesis_node(state: ResearchState):

    try:

        # Do not return private memory through A2A unnecessarily.
        allowed_fields = [
            "user_id",
            "task_id",
            "research_topic",
            "extracted_papers",
            "sharing_approval_status",
            "proposed_memory_id",
            "handoff_id",
            "workflow_status",
            "error",

        ]

        payload = {
            key: state[key]
            for key in allowed_fields
            if key in state
        }

        result = asyncio.run(
            delegate_task(
                payload,
                "academic_synthesis"
            )
        )

        if not result.get("draft_outline"):
            raise RuntimeError("No research outline generated")

        return {
            "synthesis_output": result["synthesis_output"],
            "draft_outline": result["draft_outline"],
            "citation_sources": result["citation_sources"],
            "error": None
        }

    except Exception as exc:

        return {
            "error": str(exc),
            "citation_sources": [],
            "workflow_status": "failed"
        }
