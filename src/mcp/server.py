### This is the MCP server
from mcp.server.fastmcp import FastMCP
from src.tools.paper_retrieval import retrieve_papers

HOST = "127.0.0.1"
PORT = 8001

mcp = FastMCP("Research Tools",host = HOST,port = PORT)

@mcp.tool()
def search_paper(query:str, max_results: int = 1):
    """Retrive the academic research paper from arxiv according
        to the query. it finds the most relevant paper for the
        search according to arxiv
    """

    return retrieve_papers(
        query= query,
        max_results= max_results
    )

if __name__ == "__main__":
    mcp.run(transport = "streamable-http")
