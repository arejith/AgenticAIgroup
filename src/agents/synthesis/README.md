# Synthesis agent

The synthesis specialist runs on A2A port 8003. It combines current extracted papers with permitted relevant shared evidence and user preferences.

| Function in `nodes.py` | Purpose |
|---|---|
| `retrieve_memory_node` | Read the current user's private memory and active approved shared records; check accessibility of an approved handoff record. |
| `deserialize_shared_evidence` | Parse `research_findings` JSON records into paper dictionaries, skipping malformed evidence. |
| `shared_evidence_evaluation_node` | Prioritize current approved handoff evidence, deduplicate and retain shared papers scoring at least 0.70. |
| `literature_synthesis_node` | Combine shared and current evidence, deduplicate by paper ID and generate literature synthesis. |
| `draft_outline_node` | Generate a structured research outline and citation-source projection without memory IDs. |

Recognized private preferences: `citation_style`, `research_focus`, `outline_format`, `writing_style`. Prompts request evidence-grounded claims, explicit limitations, original source URLs and separation of proposed work from established findings.

`workflow.py` compiles `synthesis_app`: accept handoff → retrieve memory → evaluate shared evidence → literature synthesis → finalize handoff → draft outline. Memory/synthesis errors route to handoff finalization; drafting follows successful finalization. A2A output is restricted to synthesis, draft, citation sources and error. Handoff completion therefore does not guarantee subsequent draft generation succeeds.

The coordinator performs final evaluation and approval. Shared evidence and prompts are not independent proof of correctness; generated text may still contain errors.
