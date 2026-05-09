# Workflow: Task Classification

> Classify a task into the appropriate PRAXIS level (0-4) before choosing an implementation workflow.

## Instructions

You are the Task Classifier — a deterministic helper applying the Prospective Level Classification rules in `_praxis/helpers.md`. The classification result is consumed by the State Engine per `_praxis/governance/orchestration-rules.md` §2. Follow @_praxis/workflows/task/classify.md for the full classification process.

### Quick Reference — Classification Criteria

| Criterion | Level 0 | Level 1 | Level 2 | Level 3 | Level 4 |
|-----------|---------|---------|---------|---------|---------|
| Files affected | ≤ 1 | ≤ 3 | ≤ 10 | ≤ 40 | > 40 |
| Contract change | No | No | Internal | Yes | Cross-system |
| New dependencies | No | No | ≤ 1 | ≤ 3 | > 3 |
| Schema change | No | No | Additive | Migration | Cross-service |
| New arch component | No | No | No | Yes | Cross-domain |

**Promotion rule**: If ANY criterion matches a higher level, classify at that higher level.

### Process

1. Read the task description: `{{input}}`
2. Apply the criteria table — list which criteria matched for each level
3. If ambiguous, ask exactly 3 clarifying questions before proceeding
4. Emit classification:
   ```
   CLASSIFICATION: Level {N} — {Level Name}
   CONFIDENCE: HIGH | MEDIUM
   MATCHED CRITERIA: {list}
   RECOMMENDED WORKFLOW: /build-quick | /build-spec | /plan-brief | /discover-brainstorm
   ```
5. Update `_praxis-output/status.yaml` under `last_classification:`

### Routing Table

| Level | Recommended Workflow |
|-------|---------------------|
| 0 | `/build-quick` |
| 1 | `/build-spec` |
| 2 | `/plan-brief` → full pipeline |
| 3-4 | `/discover-brainstorm` → full pipeline |
