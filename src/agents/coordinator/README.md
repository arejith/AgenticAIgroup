# Coordinator agent

`nodes.py` discovers both configured local A2A agent cards (`discover_agents`), matches skill IDs (`select_agent`) and delegates through `delegate_task`. `delegate_research_node` requires extracted evidence; `delegate_synthesis_node` sends an allowlisted payload and receives synthesis, outline and citation sources. Exceptions return failed workflow state.

`workflow.py` builds and compiles `coordinator_app` using `InMemorySaver`. Its `goal_evaluation_node` supplies the configured Gemini model to the evaluation wrapper.

## Execution order

```text
START → delegate_research → shared_memory_proposal
 → shared_memory_approval → agent_handoff → delegate_synthesis
 → deterministic_evaluation → symbolic_release_gate
 → llm_goal_evaluation → human_approval → save_outline → END
```

Conditional edges stop on errors; sharing rejection can continue, but final rejection cannot save. Release eligibility requires passing evaluation flags and gate checks. The CLI resumes interrupted nodes using the same thread ID.

The coordinator imports shared-memory proposal logic from research nodes and approval, handoff, evaluation and persistence logic from `src/workflows`. It trusts specialist-supplied citation sources; independent evidence authorization and binding evaluation to an immutable draft are not implemented. Discovery currently requires both configured endpoints to respond. No replanning cycle is present.
