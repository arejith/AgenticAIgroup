import json
from uuid import uuid4

import httpx

from a2a.client import A2ACardResolver, A2AClient
from src.observability import traceable_run,get_trace_headers

from a2a.types import (
    MessageSendParams,
    SendMessageRequest,
    Task,
    TaskState
)

@traceable_run("call_agent[a2aclient]", "chain")
async def call_agent(agent_url, state):

    trace_headers = get_trace_headers()

    async with httpx.AsyncClient(timeout=300.0,headers=trace_headers) as http_client:

        # Discover Agent Card
        resolver = A2ACardResolver(
            httpx_client=http_client,
            base_url=agent_url
        )

        card = await resolver.get_agent_card()

        print("[A2A AGENT DISCOVERED]", card.name)

        # Create A2A client
        client = A2AClient(
            httpx_client=http_client,
            agent_card=card
        )

        # Construct request
        request = SendMessageRequest(
            id=str(uuid4()),
            params=MessageSendParams(
                message={
                    "role": "user",
                    "messageId": str(uuid4()),
                    "parts": [
                        {
                            "kind": "text",
                            "text": json.dumps(state)
                        }
                    ]
                }
            )
        )

        # Send task
        response = await client.send_message(request)

        task = getattr(response.root, "result", None)

        if not isinstance(task, Task):
            raise RuntimeError("Expected an A2A task response")

        print("[A2A TASK STATUS]", task.status.state)

        if task.status.state != TaskState.completed:

            print("[A2A ERROR DETAILS]")
            print(task.status.model_dump_json(indent=2))

            raise RuntimeError(
                f"A2A task not completed: {task.status.state}"
                )

        # Extract artifact
        for artifact in task.artifacts or []:

            if artifact.name == "workflow_result":

                for part in artifact.parts:

                    if part.root.kind == "text":

                        return json.loads(part.root.text)

        raise RuntimeError("Workflow artifact not found")