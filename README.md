# Agentic Academic Research Assistant

ITS 58100 group project: a command-line, multi-agent application that retrieves academic papers, extracts evidence, synthesizes literature and prepares a research outline for human approval. It uses LangGraph, Gemini, A2A, MCP, SQLite and LangSmith.

**Author Name ** : Ajaykumar Rejith


## Setup

From the repository root, using Python 3.11:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

On Windows PowerShell, activate with `.venv\Scripts\Activate.ps1`. Create `src/.env` locally (never commit it):

```dotenv
GOOGLE_API_KEY=your_google_api_key
GEMINI_MODEL=your_available_gemini_model
LANGSMITH_TRACING=true
LANGSMITH_API_KEY=your_langsmith_api_key
LANGSMITH_PROJECT=Agentic_AI_Final_Project
LANGSMITH_HIDE_INPUTS=true
LANGSMITH_HIDE_OUTPUTS=true
LANGCHAIN_CALLBACKS_BACKGROUND=false
```

LangSmith is optional; set `LANGSMITH_TRACING=false` if not using it. Gemini and arXiv retrieval require network access. Use a model available to your Google account.

## Run

Start each command in a separate terminal from the repository root with the virtual environment active:

| Component | Command | Endpoint |
|---|---|---|
| MCP tools | `python -m src.mcp.server` | `127.0.0.1:8001/mcp` |
| Research agent | `python -m src.a2a.server research` | `127.0.0.1:8002/` |
| Synthesis agent | `python -m src.a2a.server synthesis` | `127.0.0.1:8003/` |
| Coordinator / CLI | `python -m src.main` | Terminal |

The CLI initializes `campus_memory.db` and registers `student_01` and `student_02`. Run all processes from the same directory so they use the same database. Select a user, choose **Start research task**, enter a topic and review the two approval prompts. Rejecting sharing permits the current research task to continue; rejecting the final outline prevents saving it. Menu option 5 lists the current user's approved research.

## Architecture

```mermaid
flowchart TD
 U[Human / CLI] --> C[Coordinator LangGraph]
 C -->|A2A| R[Research agent]
 R -->|MCP| T[arXiv retrieval]
 R --> C
 C --> P[Shared memory approval]
 P --> D[(SQLite)]
 P --> H[Recorded handoff]
 H -->|A2A| S[Synthesis agent]
 D --> S
 S --> E[Deterministic evaluation]
 E --> G[Symbolic release gate]
 G --> J[LLM goal evaluation]
 J --> A[Final human approval]
 A -->|Approved| V[Save artifact]
 V --> D
```

Research, synthesis and goal evaluation use Gemini. Failed checks terminate the coordinator path before saving. LangSmith traces span the coordinator, specialist agents and MCP tool calls when enabled.

## Repository guide

- [Source entry points](src/README.md)
- [Agents](src/agents/README.md): [coordinator](src/agents/coordinator/README.md), [research](src/agents/research/README.md), [synthesis](src/agents/synthesis/README.md)
- [A2A](src/a2a/README.md) and [MCP](src/mcp/README.md)
- [Memory](src/memory/README.md), [tools](src/tools/README.md), [workflows](src/workflows/README.md), [prompts](src/prompts/README.md)

## Verification guide

Run `python -m compileall -q src` for syntax checking. Suggested live scenarios (record actual results separately): approve a normal task and retrieve its artifact; reject final approval and confirm no artifact is created; reject sharing and verify current evidence remains usable; switch users and check private isolation; change citation style and run a new task; stop MCP and verify failure without saving; inspect LangSmith metadata and error fields. No standalone test suite is included in this snapshot.

## Limitations

This is a local educational prototype with simulated identities, not authenticated production services. SQLite is persistent but coordinator checkpoints and A2A task storage are in memory. arXiv coverage, bounded PDF extraction and model-generated findings limit research completeness. Citation checks establish consistency with supplied evidence, not independent provenance or scientific truth. There is HTTP retry handling but no explicit agent-level replanning loop in the uploaded graph. Trace hiding settings reduce exposure but raw exceptions and terminal output still need review. Never use confidential research or real personal data in the demo.
