# Prompts

This package currently contains only `__init__.py` and documentation. There are no standalone prompt templates here.

Prompts are defined inline in [research nodes](../agents/research/nodes.py) (planning, relevance and extraction), [synthesis nodes](../agents/synthesis/nodes.py) (shared evidence relevance, literature synthesis and outline) and [evaluation](../workflows/evaluation.py) (skeptical goal assessment).

Structured response schemas are in [states.py](../workflows/states.py) and `GoalAssessment` is in `evaluation.py`. If prompts are extracted into this package later, preserve the input variables, schema constraints and evidence-handling instructions. No prompt refactoring is included in this snapshot.
