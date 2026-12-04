# Agent-to-Agent (A2A) communication

| File | Responsibility |
|---|---|
| `agent_cards.py` | Agent cards and skill IDs: `academic research` at port 8002 and `academic_synthesis` at port 8003. |
| `client.py` | `call_agent()` resolves a card, sends serialized state, checks task completion and extracts the `workflow_result` artifact. |
| `server.py` | `ResearchAgentExecutor` invokes the selected graph, reports task status and publishes filtered JSON output; `serve_a2a()` starts Uvicorn. |

Start `python -m src.a2a.server research` and `python -m src.a2a.server synthesis` from the root. Both bind to loopback. The coordinator discovers the cards and selects the required skill.

`filter_output()` permits research query/paper/extraction fields and error for research; synthesis output, draft, citation sources and error for synthesis. Raw private/shared memory collections are excluded from synthesis responses. The coordinator also limits its synthesis request fields. `TraceContextMiddleware` and client trace headers link distributed LangSmith runs.

Task storage is in memory, cancellation is not implemented and the local protocol endpoints do not implement production authentication. Output allowlists do not sanitize arbitrary generated text or exception messages. Server failures currently log and return raw exception text.
