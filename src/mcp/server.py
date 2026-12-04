### This is the MCP server
from mcp.server.fastmcp import FastMCP
from src.tools.paper_retrieval import retrieve_papers
from src.observability import traceable_run,TraceContextMiddleware
from langsmith import tracing_context
from mcp.server.fastmcp import Context
import uvicorn


HOST = "127.0.0.1"
PORT = 8001

mcp = FastMCP("Research Tools",host = HOST,port = PORT)

@traceable_run("mcp_search_paper[server]", "tool")
def traced_search_paper(query: str, max_results: int = 1):

    return retrieve_papers(
        query=query,
        max_results=max_results
    )

@mcp.tool()
def search_paper(query:str,
                 ctx : Context,
                  max_results: int = 1):
    """Retrive the academic research paper from arxiv according
        to the query. it finds the most relevant paper for the
        search according to arxiv
    """
    request = ctx.request_context.request
    headers = getattr(request, "headers", {})

    trace_header = headers.get("langsmith-trace")
    print("[MCP TRACE HEADER PRESENT]", bool(trace_header))

    if trace_header:

        with tracing_context(
                parent={"langsmith-trace": trace_header}
            ):

            return traced_search_paper(
                query=query,
                max_results=max_results
            )

    return traced_search_paper(
        query= query,
        max_results= max_results
    )


def serve_mcp():

    app = mcp.streamable_http_app()

    app = TraceContextMiddleware(app)

    uvicorn.run(
        app,
        host=HOST,
        port=PORT
    )

if __name__ == "__main__":
   serve_mcp()
