import os
import atexit
from langsmith import Client, traceable, get_current_run_tree,tracing_context
from src.config import load_environment
load_environment()

class TraceContextMiddleware:

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):

        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        headers = {
            key.decode("latin-1").lower():
            value.decode("latin-1")
            for key, value in scope.get("headers", [])
        }

        trace_header = headers.get("langsmith-trace")

        if not trace_header:
            await self.app(scope, receive, send)
            return

        parent_headers = {
            "langsmith-trace": trace_header
        }

        with tracing_context(parent=parent_headers):

            await self.app(scope, receive, send)



def add_trace_metadata(metadata: dict):

    try:

        run = get_current_run_tree()

        if run is not None:
            run.add_metadata(metadata)

    except Exception as e:

        print(
            "[OBSERVABILITY] Metadata recording failed: "
            f"{type(e).__name__}"
        )

def get_trace_headers():

    try:

        run = get_current_run_tree()

        if run is None:
            return {}

        headers = run.to_headers()

        return {
            key: value
            for key, value in headers.items()
            if key.lower() == "langsmith-trace"
        }

    except Exception as e:

        print(
            "[OBSERVABILITY] Trace propagation failed: "
            f"{type(e).__name__}"
        )

        return {}

def trace_failure(error_type: str):
    add_trace_metadata({
        "execution_status": "failed",
        "error_type": error_type
    })

def traceable_run(name, run_type="chain"):

    return traceable(
        name= name,
        run_type= run_type,
        process_inputs= lambda inputs : {},
        process_outputs= lambda outputs : {},
    )

def flush_traces():
    if os.getenv("LANGSMITH_TRACING","").lower() == "true":
        try:
            Client().flush()
        except Exception as e:
            print(f"[OBSERVABILITY] Trace flush failed: "
                f"{type(e).__name__}"
            )

atexit.register(flush_traces)