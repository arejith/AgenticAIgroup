import asyncio
import json
import sys
from uuid import uuid4

import uvicorn

from a2a.server.agent_execution import AgentExecutor, RequestContext
from a2a.server.events import EventQueue
from a2a.server.apps import A2AStarletteApplication
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.tasks import InMemoryTaskStore, TaskUpdater
from src.observability import traceable_run,TraceContextMiddleware

from a2a.types import Part, TextPart
from a2a.utils import new_agent_text_message

from .agent_cards import research_card, synthesis_card

from ..agents.research.workflow import research_app
from ..agents.synthesis.workflow import synthesis_app


def filter_output(result, agent_type):

    if agent_type == "research":

        allowed_fields = [
            "search_queries",
            "retrieved_papers",
            "evaluated_papers",
            "selected_papers",
            "extracted_papers",
            "extracted_data",
            "error"
        ]

    elif agent_type == "synthesis":

        allowed_fields = [
            "synthesis_output",
            "draft_outline",
            "citation_sources",
            "error"
        ]

    else:
        raise ValueError("Unknown agent type")

    return {
        key: result[key]
        for key in allowed_fields
        if key in result
    }


class ResearchAgentExecutor(AgentExecutor):

    def __init__(self, workflow, agent_type):
        self.workflow = workflow
        self.agent_type = agent_type

    @traceable_run("execute_agent[a2aServer]", "chain")
    async def execute(
        self,
        context: RequestContext,
        event_queue: EventQueue
    ):

        task_id = context.task_id or str(uuid4())
        context_id = context.context_id or str(uuid4())

        updater = TaskUpdater(
            event_queue,
            task_id,
            context_id
        )

        try:
            await updater.submit()
            await updater.start_work()

            state = json.loads(context.get_user_input())

            print("[A2A TASK STARTED]", task_id)

            result = await asyncio.to_thread(
                self.workflow.invoke,
                state
            )

            if result.get("error"):
                raise RuntimeError(result["error"])

            result = filter_output(
                                    result,
                                    self.agent_type
                                )

            await updater.add_artifact(
                [
                    Part(
                        root=TextPart(
                            text=json.dumps(result)
                        )
                    )
                ],
                name="workflow_result"
            )

            await updater.complete()

            print("[A2A TASK COMPLETED]", task_id)

        except Exception as exc:

            print("[A2A TASK FAILED]", task_id)
            print("[A2A ERROR]", repr(exc))

            await updater.failed(
                message=new_agent_text_message(
                    str(exc),
                    context_id=context_id,
                    task_id=task_id
                )
            )

    async def cancel(
        self,
        context: RequestContext,
        event_queue: EventQueue
    ):
        raise NotImplementedError("Cancellation not supported")


def serve_a2a(agent_type):

    if agent_type == "research":

        card = research_card
        workflow = research_app
        port = 8002

    elif agent_type == "synthesis":

        card = synthesis_card
        workflow = synthesis_app
        port = 8003

    else:
        raise ValueError("Unknown agent type")

    handler = DefaultRequestHandler(
        agent_executor=ResearchAgentExecutor(workflow,
                                             agent_type),
        task_store=InMemoryTaskStore()
    )

    server = A2AStarletteApplication(
        agent_card=card,
        http_handler=handler
    )

    app = server.build()
    app = TraceContextMiddleware(app)

    uvicorn.run(
        app,
        host="127.0.0.1",
        port=port
    )


if __name__ == "__main__":
    serve_a2a(sys.argv[1])