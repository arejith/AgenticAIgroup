import json
import httpx
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client
from src.observability import traceable_run,get_trace_headers

MCP_URL = "http://127.0.0.1:8001/mcp"

@traceable_run("mcp_search_paper[client]","tool")
async def mcp_search_papers(query:str, max_results: int = 1 ):
    trace_headers = get_trace_headers()
    async with httpx.AsyncClient(headers=trace_headers,timeout=300.0) as http_client:
        async with streamable_http_client(MCP_URL,http_client=http_client) as (reader,writer,_):
            async with ClientSession(reader,writer) as session:
                await session.initialize()
                listed = await session.list_tools()
                tools = [tool.name for tool in listed.tools]
                print("[MCP DISCOVERY]", tools)

                if "search_paper" not in tools:
                    raise RuntimeError("Required MCP tool unavailable")

                result = await session.call_tool(
                    "search_paper",
                    {
                        "query" : query,
                        "max_results" : max_results
                    }
                )

                if result.isError:
                    raise RuntimeError("MCP search_paper tool failed")

                print("[MCP TOOL EXECUTED ] search_paper")

                if result.structuredContent is not None:
                    return result.structuredContent.get(
                        "result", result.structuredContent
                    )

                return [
                    json.loads(part.text)
                    for part in result.content
                    if part.type == "text"
                ]