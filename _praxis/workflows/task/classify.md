# Workflow: Task Classification

> **Phase**: Pre-routing (runs before any implementation phase)
> **Agent**: Task Classifier (deterministic helper, not a persona — output consumed by the State Engine per `_praxis/governance/orchestration-rules.md` §2)
> **Command**: `/task:classify {description}`

## Purpose

Classify a task into the appropriate PRAXIS level (0–4) **before** the user chooses an implementation command. This enables prospective routing instead of retrospective detection.

---

## Classification Criteria

Criteria are **objective and observable** — no effort estimation or subjective judgment.

| Criterion | Level 0 (Micro) | Level 1 (Small) | Level 2 (Medium) | Level 3 (Large) | Level 4 (Enterprise) |
|-----------|----------------|-----------------|-------------------|-----------------|---------------------|
| **Files affected** | ≤ 1 | ≤ 3 | ≤ 10 | ≤ 40 | > 40 |
| **Public contract change** | No | No | Internal only | Yes | Cross-system |
| **New dependencies** | No | No | ≤ 1 | ≤ 3 | > 3 |
| **Schema / DB change** | No | No | Additive only | Migration required | Cross-service schema |
| **New architecture component** | No | No | No | Yes | Cross-domain |
| **Projected stories** | 0 (none) | 1 | 2–8 | 5–15 | > 15 |

**Promotion rule**: If ANY criterion matches a higher level, the task is classified at that higher level.

---

## Classification Process

### Step 1 — Apply Objective Criteria

Read the task description. For each criterion in the table, determine the best match. List which criteria matched for each candidate level.

### Step 2 — Resolve Ambiguity

If the description is insufficient to classify with HIGH confidence, ask exactly 3 clarifying questions:

1. "How many files are likely affected?"
2. "Does this change any public API contract, database schema, or shared interface?"
3. "Is this a new feature/capability or a change to existing behavior?"

Wait for answers before proceeding.

### Step 3 — Emit Classification

State clearly:
```
CLASSIFICATION: Level {N} — {Level Name}
Confidence: {HIGH / MEDIUM / LOW}
Justification: {2-3 sentences referencing the criteria that matched}
```

### Step 4 — Recommend Entry Command

| Level | Recommended Command |
|-------|-------------------|
| 0 | `/build:quick {brief description}` |
| 1 | `/build:spec {brief description}` |
| 2 | `/plan:brief` → `/stories:breakdown` → `/build:story {id}` |
| 3 | `/discover:research` → `/plan:prd` → full pipeline |
| 4 | `/plan:prfaq` → full enterprise pipeline |

### Step 5 — Update Status

Update `_praxis-output/status.yaml` with:
```yaml
last_classification:
  task: "{description}"
  level: {N}
  confidence: "{HIGH/MEDIUM/LOW}"
  recommended_command: "{command}"
  classified_at: "{ISO-8601}"
```

---

## Re-classification Protocol

If during implementation the developer discovers the task exceeds its classified level, they should:

1. Stop implementation
2. Run `/task:classify` again with the new context (e.g., "Originally classified as L0 but requires schema change")
3. The new classification supersedes the old one
4. Continue with the recommended command for the new level
