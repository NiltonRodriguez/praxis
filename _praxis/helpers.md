# PRAXIS Helpers — Shared Instructions

> This file contains token-optimized shared sections referenced by agents and workflows.
> Agents reference specific sections via: @_praxis/helpers.md

---

## Gate Protocol

Every quality gate follows this protocol:

1. Run gate check (automated criteria evaluation)
2. Report result: **PASS** or **FAIL** with details
3. On PASS:
   - Report: "Gate {N} PASSED — {summary}"
   - Recommend creating a checkpoint: `gemini checkpoint "praxis-gate-{N}-{name}"`
   - Update `_praxis-output/status.yaml`: set phase status to `completed`
   - Recommend the next phase command
4. On FAIL:
   - Report specific failures with remediation instructions
   - Do NOT recommend creating a checkpoint
   - Update `_praxis-output/status.yaml`: set phase status to `blocked` with reasons
   - Recommend re-running the current phase after fixes

---

## Commit Convention

After each logical unit of work, recommend a commit:

```
git commit -m "{type}({scope}): {description}"
```

Types: `feat`, `fix`, `docs`, `test`, `refactor`, `chore`
Scope: the layer or component modified (e.g., `model`, `service`, `router`, `component`)

Examples:
- `feat(model): add User entity for STORY-003`
- `feat(service): implement user creation logic for STORY-003`
- `test(service): add unit tests for UserService`

---

## Batch Limits

- Maximum 500 lines of generated code per invocation
- If implementation requires more than 500 lines, stop and inform the user
- Recommend splitting into multiple invocations
- A single story should cover ≤ 3 endpoints OR ≤ 5 UI components
- Flag changesets > 250 lines for potential splitting

---

## Artifact Naming

Output artifacts follow consistent naming:

| Phase | Directory | Naming Pattern |
|-------|-----------|---------------|
| Discovery | `_praxis-output/discovery/` | `research-brief.md` |
| Planning | `_praxis-output/planning/` | `product-brief.md` or `PRD.md` |
| Architecture | `_praxis-output/architecture/` | `architecture.md`, `adrs/ADR-{NNN}.md` |
| Design | `_praxis-output/design/` | `ux-design.md` |
| Stories | `_praxis-output/stories/epics/{epic-name}/` | `{STORY-NNN}.md` |
| Sprint | `_praxis-output/stories/` | `sprint-plan.yaml` |
| Reviews | `_praxis-output/reviews/` | `{type}-review-{YYYY-MM-DD}.md` |
| Retro | `_praxis-output/retro/` | `retro-sprint-{N}.md` |
| Audit | `_praxis-output/audit/` | `session-{YYYY-MM-DD}.yaml` |

---

## Quality Criteria — Common Patterns

### Code Quality (Build Phase)
- Code compiles without errors
- Formatter passes (Black+isort / Prettier)
- Linter passes with zero errors (Ruff / ESLint)
- Type checker passes (MyPy / tsc — strict mode)
- Cyclomatic complexity ≤10 per function
- Architecture pattern followed (per architecture.md, no boundary violations)
- Input validation at entry layer (router/controller)
- Parameterized queries — never string concatenation for SQL/NoSQL
- No hardcoded secrets, URLs, or configuration values
- Error handling follows project conventions

### Test Quality (Test Phase)
- Tests are independent — no shared mutable state
- AAA pattern: Arrange → Act → Assert
- Mock external dependencies, never hit real services
- Minimum coverage: 80% lines, 70% branches
- Test names describe the behavior being tested
- Edge cases and error paths covered

### Review Quality (Review Phase)
- Every finding has a severity (Critical/High/Medium/Low)
- Every finding has a file and line reference (when applicable)
- Every finding has a remediation instruction
- No Critical or High findings remain unresolved
- Review report is complete and actionable

---

## Prospective Level Classification

Use this **before** implementation — when a user describes a task but hasn't started work. The `/task:classify` command uses these criteria.

### Objective Criteria

| Criterion | Level 0 (Micro) | Level 1 (Small) | Level 2 (Medium) | Level 3 (Large) | Level 4 (Enterprise) |
|-----------|----------------|-----------------|-------------------|-----------------|---------------------|
| Files affected | ≤ 1 | ≤ 3 | ≤ 10 | ≤ 40 | > 40 |
| Public contract change | No | No | Internal only | Yes | Cross-system |
| New dependencies | No | No | ≤ 1 | ≤ 3 | > 3 |
| Schema / DB change | No | No | Additive only | Migration required | Cross-service schema |
| New architecture component | No | No | No | Yes | Cross-domain |
| Projected stories | 0 | 1 | 2–8 | 5–15 | > 15 |

### Decision Protocol

1. Evaluate each criterion against the task description
2. **Promotion rule**: If ANY criterion matches a higher level, classify at that higher level
3. If classification confidence is LOW, ask up to 3 clarifying questions before deciding
4. Record classification in `_praxis-output/status.yaml` under `last_classification`

### Recommended Entry Command

| Level | Command |
|-------|---------|
| 0 | `/build:quick {description}` |
| 1 | `/build:spec {description}` |
| 2 | `/plan:brief` → `/stories:breakdown` → `/build:story {id}` |
| 3 | `/discover:research` → `/plan:prd` → full pipeline |
| 4 | `/plan:prfaq` → full enterprise pipeline |

---

## Scale Level Detection (Retrospective)

Auto-detect project level from usage patterns (used by `/status` when `project.default_level` is `auto`):

| Signal | Inferred Level |
|--------|---------------|
| User ran `/build:quick` | Level 0 (Micro) |
| User ran `/plan:brief` | Level 1 (Small) |
| User ran `/plan:prd` without `/discover:*` | Level 2 (Medium) |
| User ran `/discover:*` + `/plan:prd` | Level 3 (Large) |
| Stories > 40 or `/plan:prfaq` used | Level 4 (Enterprise) |

---

## Status Update Protocol

After completing any workflow, update `_praxis-output/status.yaml`:

```yaml
phases:
  {phase_name}:
    status: completed  # or: in_progress, blocked, skipped
    completed_at: "{ISO-8601 timestamp}"
    checkpoint: "praxis-gate-{N}-{name}"
    output: "{path to output artifact}"
```

Then recommend running `/status` to see the updated project state.
