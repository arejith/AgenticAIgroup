# Agents

Three packages separate coordination from two LLM-powered specialists. All use the common `ResearchState` schema.

| Package | Role | Interface |
|---|---|---|
| [coordinator](coordinator/README.md) | Discover and delegate, coordinate approvals, evaluate and save | `coordinator_app` |
| [research](research/README.md) | Plan searches, retrieve, score and extract evidence | `research_app` via A2A |
| [synthesis](synthesis/README.md) | Retrieve permitted memory, synthesize and draft | `synthesis_app` via A2A |

Each package contains `nodes.py`, `workflow.py` and a package marker. The coordinator uses an in-memory checkpoint; specialists compile independent graphs. Communication uses A2A artifacts and a recorded SQLite handoff; MCP is used by research for paper retrieval. There is no direct specialist-to-specialist network call in this implementation.
