# Model Context Protocol (MCP)

The MCP layer exposes academic retrieval as a discoverable tool instead of calling arXiv directly from the research graph.

- `server.py`: FastMCP registers `search_paper(query, ctx, max_results=1)`, delegates to `traced_search_paper()` and then `retrieve_papers()`. `serve_mcp()` starts the streamable HTTP app with trace-context middleware on `127.0.0.1:8001`.
- `client.py`: `mcp_search_papers()` opens an HTTP session (300-second timeout), initializes MCP, lists tools, verifies `search_paper` exists, invokes it and decodes structured or text results. Tool errors raise exceptions.

Start from the root with `python -m src.mcp.server`. The client uses `http://127.0.0.1:8001/mcp`. LangSmith trace headers are propagated and restored from request context; client/server spans are named `mcp_search_paper[client]` and `mcp_search_paper[server]`.

The server is a local prototype without production authentication. Retrieval behavior is documented in [tools](../tools/README.md).
