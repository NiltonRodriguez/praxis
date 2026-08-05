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
   - Update `_praxis-output/status.yaml` per `#status-update-protocol`: set phase status to `completed`
   - The State Engine selects the next command from `_praxis/governance/orchestration-rules.md` §2 — the agent does NOT recommend.
4. On FAIL:
   - Report specific failures with remediation instructions, mapping each to a reason code from `orchestration-rules.md` §3.
   - Do NOT recommend creating a checkpoint
   - Update `_praxis-output/status.yaml`: set phase status to `blocked` with the verdict block per `#gate-verdict-schema`
   - The State Engine determines remediation routing — including SYNC-1 routing for canvas-related failures (see `orchestration-rules.md` §4).

## Gate Verdict Schema

Every gate writes a verdict block to `status.yaml.gates.gate_{N}` and emits a structured report. The schema is the contract between agents (which compute the verdict) and the State Engine (which routes on it). Reason codes are stable strings — see `orchestration-rules.md` §3 for the canonical list.

```yaml
gates:
  gate_{N}:
    status: pass | fail | blocked | unknown
    score: 0-100 | null               # gates 4 (readiness), 8 (coverage)
    blocking_findings: integer        # gates 7 / 9 (critical+high count)
    last_run: "{ISO-8601}"
    reasons:                          # one entry per failure cause; empty on pass
      - code: "<reason-code>"
        detail: "<human-readable detail>"
        artifact: "<path to evidence>"
    canvas_drift:                     # populated only when sync-check hook flags drift
      detected: bool
      story_id: "STORY-NNN" | null
      diff_files: ["<paths>"]
```

### How the verdict reaches `status.yaml`

The agent **computes** the verdict; the verdict-writer script **persists** it. These are two
separate responsibilities and the split is deliberate: the script owns the write format, the
`phases.{name}.status` side effect and the `metrics.gates_passed` increment, so those cannot
drift between agents.

The writer is **not** a hook. It is argument-driven and must be invoked explicitly, because a
tool-event hook has no way to know which gate ran or what the verdict was. Every gate-bearing
workflow ends by calling it via `run_terminal_command`:

```bash
# Unix
bash .gemini/scripts/gate-verdict.sh --gate 7 --status fail \
  --blocking-findings 2 \
  --reason-code OPERATIONS_NOT_IMPLEMENTED \
  --reason-detail "createUser not implemented" \
  --reason-artifact "_praxis-output/reviews/gate-7-STORY-003.md"
```

```powershell
# Windows
powershell -NoProfile -File .gemini/scripts/gate-verdict.ps1 -Gate 7 -Status fail `
  -BlockingFindings 2 -ReasonCode OPERATIONS_NOT_IMPLEMENTED
```

**Rule VERDICT-WRITE-1:** an agent never hand-edits `gates.*` in `status.yaml`. It either
invokes the script, or — if the script's dependency is unavailable (`yq` on Unix,
`powershell-yaml` on Windows) — it reports the verdict block in its output and states plainly
that state was **not** persisted. It must not report a gate as recorded when it was not.

Agents still write `phases.{name}.status` and `output` directly per `#status-update-protocol`;
the script overwrites `phases.{name}.status` when it runs.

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

gates:
  gate_{N}:                  # see #gate-verdict-schema for full structure
    status: pass | fail | blocked | unknown
    last_run: "{ISO-8601}"
    # ...remaining verdict fields

routing:
  next_command: "{command emitted by State Engine — advisory}"
```

The State Engine — not the agent — owns the `routing.next_command` and `gates.*` writes via `.gemini/scripts/gate-verdict.{sh,ps1}`. Agents write `phases.{name}.status` and `output`.

Then run `/status` to see the updated project state — `/status` reads `orchestration-rules.md` §2 and reports the next command by table lookup, not by LLM judgment.

---

## Canvas Location Resolution

The REASONS Canvas lives in different locations by tier. Every command that reads or writes a canvas resolves the location via this rule, not by hardcoded paths.

| Tier (`project.level`) | Canvas location | How to read | How to update |
|---|---|---|---|
| 0, 1 | Inline in `.gemini/specs/SPEC-{NNN}.md` (slim REASONS section) | Read the spec file directly; canvas sections are subheadings within | Edit the spec file in place |
| 2 | Inline in `_praxis-output/stories/epics/{epic}/STORY-{NNN}.md` (full REASONS section) | Read the story file; REASONS sections are top-level subsections | Edit the story file in place |
| 3, 4 | Standalone at `_praxis-output/stories/epics/{epic}/canvases/STORY-{NNN}-canvas.md` | Read the story file's `Canvas:` frontmatter field, follow the link | Edit the canvas file directly; the wrapper story file is not modified by SPDD updates |

**Resolution algorithm** (used by `/build:story`, `/spdd:prompt-update`, `/spdd:sync`, Code Reviewer):

```
1. Read project.level from status.yaml (resolve "auto" via #scale-level-detection).
2. If level <= 1: load .gemini/specs/SPEC-{id}.md → REASONS subheadings inline.
3. If level == 2: load _praxis-output/stories/epics/*/STORY-{id}.md → REASONS subsections inline.
4. If level >= 3:
   a. Load _praxis-output/stories/epics/*/STORY-{id}.md.
   b. Read the `Canvas:` field from frontmatter.
   c. Load the file at that path — this is the canvas.
```

**Rule CANVAS-1:** Agents must NOT branch on tier internally. They call this resolver via `@_praxis/helpers.md#canvas-location-resolution` and operate on the resolved location.

**Rule CANVAS-2:** The output_path template `_praxis-output/stories/epics/{epic}/canvases/{story_id}-canvas.md` is canonical. Do not invent alternative paths.

---

## Canvas Events

Canvas evolution is tracked as first-class audit events (per `_praxis/governance/orchestration-rules.md` §4 and `_praxis/agents/process-analyst.md`). Events are appended to the per-session audit file at `_praxis-output/audit/session-{date}.yaml` under a `canvas_events:` block (additive — does not displace existing audit fields).

### Event schema

```yaml
canvas_events:
  - id: "evt-{ulid}"                       # ULID — sortable by time, collision-resistant
    timestamp: "{ISO-8601}"
    story_id: "STORY-NNN"
    canvas_path: "<resolved path from #canvas-location-resolution>"
    event: "created" | "updated" | "synced"
    sync_direction: "SYNC-1" | "SYNC-2" | null    # null only for "created"
    trigger: "stories:breakdown" | "spdd:prompt-update" | "spdd:sync" | "gate-7-fail" | "gate-8-fail" | "manual"
    sections_changed: ["R", "E", "A", "S", "O", "N", "Safeguards"]   # subset; empty for "created"
    diff_hash: "sha256:..."                # hash of canonicalized canvas before+after; "created" hashes empty+after
    actor: "scrum-master" | "code-reviewer" | "human"
    gate_context:                          # populated only when trigger is a gate failure
      gate: 7 | 8
      reason_code: "<from orchestration-rules.md §3>"
```

### Event triggers

| Command / Event | event | sync_direction | trigger |
|---|---|---|---|
| `/stories:breakdown` writes a new canvas | `created` | `null` | `stories:breakdown` |
| `/spdd:prompt-update` updates a canvas | `updated` | `SYNC-1` | `spdd:prompt-update` (or `gate-{7,8}-fail` when invoked by Engine) |
| `/spdd:sync` mirrors a refactor into the canvas | `synced` | `SYNC-2` | `spdd:sync` |
| `sync-check` hook detects drift | `updated` | `SYNC-2` (drift detected) | `manual` (caller is hook) |

### Writer

Events are written by `.gemini/scripts/audit-canvas.{sh,ps1}`. No LLM is in the writer path — pure shell + sha256 hashing. Zero token cost per event. Process Analyst reads these blocks during `/retro:run` to compute canvas-churn metrics.
