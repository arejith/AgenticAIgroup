# Shared workflow components

| File | Responsibility |
|---|---|
| `states.py` | `ResearchState` TypedDict and Pydantic schemas for planning, relevance and extraction. |
| `approval.py` | Shared-memory and final-outline human interrupts, decision validation and approval metadata. |
| `handoff.py` | Create, accept and finalize recorded agent handoffs. |
| `evaluation.py` | Deterministic checks, strict boolean `GoalAssessment`, Gemini judge and node wrappers. |
| `release_gate.py` | URL normalization, symbolic citation rules and release decision. |
| `routing.py` | Conditional edges and `is_release_eligible()` checks. |
| `persistence.py` | Validate release eligibility and human approval, save artifact and record outcome. |

## Release sequence

1. `eval_case()` checks topic, evidence presence/shape, synthesis, outline and References heading.
2. `release_gate()` checks evidence and URL validity, References heading, cited source and consistency of report URLs with supplied evidence. Malformed inputs are blocked.
3. `evaluate_goal()` uses a Pydantic-parsed LLM assessment of topic relevance, grounding, synthesis, gaps, limitations and goal achievement. All required booleans must pass.
4. `is_release_eligible()` checks state flags, gate decision, gate checks and failed-rule list; the human approval node and persistence node enforce eligibility.
5. Final human approval is required before `save_outline_node()` calls the artifact repository.

Evaluation metadata records boolean outcomes and failed rule names, not free-text judge reasoning. Approval interrupts intentionally omit research content; the CLI reads it from checkpoint state. Persistence records saved/blocked/failed outcomes. Failure metadata does not necessarily change LangSmith's native run status.

The symbolic gate does not independently authenticate evidence or verify every scientific claim. Eligibility flags are not cryptographically bound to a draft. The uploaded routing module contains two definitions of `route_after_goal_evaluation`; Python uses the later one. These are documentation observations, not code changes.
