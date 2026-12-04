# Persistent memory and artifacts

SQLite database: `campus_memory.db` relative to the process working directory. `initialize_database()` creates/migrates tables and `register_demo_user()` registers two simulated users.

| File | Responsibility |
|---|---|
| `memory.py` | Database context, identity/agent checks, private and shared memory lifecycle, handoff records and status transitions. |
| `management.py` | CLI views and management for private memory, shared memory and approved artifacts. |
| `artifacts.py` | Save approved outlines and retrieve owner-only artifacts. |

## Data and access policy

- `users`: registered identities. Authorized agent names are `research_agent` and `synthesis_agent`.
- `memories`: private records are owner-scoped; `get_memory()` and `update_memory()` reject cross-user access. Updates supersede prior active records in the category.
- Shared records: `propose_shared_memory()` creates pending records for permitted research categories; `decide_shared_memory()` requires the owner and pending status. `get_shared_memories()` returns active records approved by their owner, including permitted records from other users. Owners may revoke, mark stale or correct records; correction supersedes the old record and creates a new pending record.
- `sharing_approvals`: records sharing decisions.
- `agent_handoffs`: records task transfer; receiving agent controls valid status transitions from pending to in progress and then completed/failed (pending can also fail).
- `research_artifacts`: `save_research_artifact()` requires the persistence workflow actor, approved status and nonempty task/topic/content; `get_research_artifacts()` requires human actor and matching owner.

Memory and handoff operations use named LangSmith spans. Artifacts are traced through the persistence workflow. SQLite persists across process restarts; LangGraph checkpoints are separate and in memory.

The access checks rely on caller-supplied simulated identities and actor names. They are not cryptographic authentication. Manual shared corrections must preserve the JSON evidence format to be useful to synthesis. Do not commit the database or real user data.
