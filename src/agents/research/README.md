# Research agent

The research specialist runs on A2A port 8002 and uses Gemini structured outputs plus the MCP paper-search tool.

| Function in `nodes.py` | Purpose |
|---|---|
| `research_planning_node` | Generate one to three targeted queries. |
| `paper_retrieval_node` | Call MCP for one result per query and collect papers. |
| `paper_evaluation_node` | Score relevance from title and abstract with a reason. |
| `paper_selection_node` | Keep scores at least 0.7 and sort descending. |
| `extraction_node` | Extract structured methodology, datasets, metrics, findings and limitations. |
| `shared_memory_proposal_node` | Serialize extracted findings into a pending `research_findings` shared record; invoked by the coordinator. |

`workflow.py` compiles `research_app`: planning → retrieval → evaluation → selection → extraction. Conditional routes terminate on errors or empty retrieval/selection. Shared-memory proposal is outside this specialist graph. Evidence includes source metadata and whether it came from PDF text or abstract only. The human owner must approve the proposed shared record before it is available through shared retrieval.

Limitations: arXiv only, small retrieval budget, model-dependent relevance/extraction and no agent-level query replanning. See [MCP](../../mcp/README.md) and [tools](../../tools/README.md).
