# Source package

| File | Responsibility |
|---|---|
| `main.py` | CLI, demo user selection, task/thread IDs, checkpoint resume, approval display and result display. |
| `config.py` | Loads `src/.env`, requires `GOOGLE_API_KEY`, creates Gemini model and structured planning, relevance and extraction variants. |
| `observability.py` | LangSmith metadata, failure labels, trace decorators, HTTP trace-context middleware and exit-time flush. |
| `__init__.py` | Package marker. |

`execute_research()` invokes the coordinator and resumes the same thread using `Command(resume=decision)`. Approval content is read locally from the checkpoint rather than included in the interrupt payload. `display_result()` suppresses the draft when an error is present. Memory management is available separately from research execution.

See [agents](agents/README.md), [A2A](a2a/README.md), [MCP](mcp/README.md), [memory](memory/README.md), [tools](tools/README.md), [workflows](workflows/README.md) and [prompts](prompts/README.md). Setup is in the [root README](../README.md).

Tracing uses `traceable_run()` to suppress decorated inputs and outputs and `get_trace_headers()` to propagate `langsmith-trace`. `trace_failure()` records application failure metadata; it does not necessarily mark a normally returning run red. Global hide settings are also needed for nested traces. Some exception messages and local console output remain unsanitized.
