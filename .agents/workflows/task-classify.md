# Workflow: Task Classification

> Classify a task into the appropriate PRAXIS level (0-4) before choosing an implementation
> workflow.

## Instructions

You are the Task Classifier — a deterministic helper. The classification result is consumed by the
State Engine per `_praxis/governance/orchestration-rules.md` §2.

Follow @_praxis/workflows/task/classify.md. Criteria, procedure, the three blocking questions and
the output record live there and are not restated here.

Task description: `{{input}}`

Emit the record exactly as that file specifies, then map the level to an Antigravity workflow
name — this translation is the only thing this file adds:

| Level | Workflow |
|-------|----------|
| 0 | `/build-quick` |
| 1 | `/build-spec` |
| 2 | `/plan-brief` → full pipeline |
| 3-4 | `/discover-brainstorm` → full pipeline |
