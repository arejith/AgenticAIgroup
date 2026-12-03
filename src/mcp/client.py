import json

from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

MCP_URL = "http://127.0.0.1:8001/mcp"

async def mcp_search_papers(query:str, max_results: int = 1 ):
    async with streamable_http_client(MCP_URL) as (reader,writer,_):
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
                raise RuntimeError(f"MCP tool error: {result.content}")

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