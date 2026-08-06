# PRAXIS Orchestration Rules — State Engine Contract

> **Activation: Always On.** This file is system law (Layer 1 Methodology + Layer 3 Enforcement), not a persona.
> The State Engine — TOML commands + hooks + the deterministic rules below — owns routing.
> No agent decides "what phase comes next". Agents execute the workflow they were dispatched to.

---

## 1. State Variables

The Engine reads exactly the following keys from `_praxis-output/status.yaml`. Absent or unknown values fall back to the defaults shown.

| Key | Type | Default | Source |
|---|---|---|---|
| `project.level` | int 0–4 \| `auto` | `auto` | `/project:setup` or auto-detected per `helpers.md#scale-level-detection` |
| `phases.{name}.status` | `not-started` \| `in-progress` \| `completed` \| `blocked` \| `skipped` | `not-started` | Written by Engine after each gate |
| `current.phase` | phase name | `discover` | Last phase started |
| `current.story` | `STORY-NNN` \| null | null | Active build/test target |
| `gates.gate_{N}.status` | `pass` \| `fail` \| `blocked` \| `unknown` | `unknown` | Gate verdict script output |
| `gates.gate_{N}.score` | int 0–100 \| null | null | Architecture/coverage scores |
| `gates.gate_{N}.blocking_findings` | int | 0 | Critical/High counts from reviews |
| `metrics.gates_passed` | int | 0 | Count of gates with `pass` status |
| `metrics.canvas_updates` | int | 0 | Total `updated` events this sprint |
| `last_classification` | object \| null | null | `/task:classify` output |
| `specs[]` | list of `{id, status}` | `[]` | L0/L1 lightweight specs |
| `quick_tasks[]` | list of `{id, status}` | `[]` | L0 task tracking |
| `routing.next_command` | string | null | Last command computed by Engine (advisory) |

**Rule STATE-1:** When a key is `unknown` or absent, the Engine must NOT guess. It either consults the artifact filesystem (per `helpers.md#status-update-protocol`) to compute the value, or recommends the user run `/status` to refresh state.

---

## 2. Phase Transition Table

Routing is a pure lookup. `IF (current_phase, gate_status, project.level)` THEN `(next_command, agent, approval_mode)`.

| Current phase | Gate verdict | Tier filter | → Next command | Agent | Approval |
|---|---|---|---|---|---|
| (none) | — | L0 | `/build:quick {desc}` | backend-developer / frontend-developer | `auto_edit` |
| (none) | — | L1 | `/build:spec {desc}` | backend-developer / frontend-developer | `auto_edit` |
| (none) | — | L2 | `/plan:brief` | product-manager | `approve_always` |
| (none) | — | L3 | `/discover:research` | analyst | `approve_always` |
| (none) | — | L4 | `/plan:prfaq` | product-manager | `approve_always` |
| `discover` | gate_1 = pass | L3+ | `/plan:prd` | product-manager | `approve_always` |
| `plan` | gate_2 = pass | any | `/validate:requirements` | validator | `approve_always` |
| `validate` | gate_3 = pass | any | `/architect:design` | architect | `approve_always` |
| `architect` | gate_4 = pass AND `gates.gate_4.score >= 90` | L3+ | `/design:ux` | ux-designer | `approve_always` |
| `architect` | gate_4 = pass AND `gates.gate_4.score >= 90` | L2 | `/stories:breakdown` | scrum-master | `approve_always` |
| `design` | gate_5 = pass | L3+ | `/stories:breakdown` | scrum-master | `approve_always` |
| `stories` | gate_6 = pass | any | `/build:story {next-story-id}` | backend-developer / frontend-developer | `auto_edit` |
| `build` | gate_7 = pass (per story) | any | `/test:generate {story-scope}` | test-engineer | `auto_edit` |
| `build` | gate_7 = fail (logic) | any | `/spdd:prompt-update {story-id}` | scrum-master | `approve_always` |
| `test` | gate_8 = pass | any | `/review:security` | security-reviewer | `approve_always` |
| `test` | gate_8 = fail (logic) | any | `/spdd:prompt-update {story-id}` | scrum-master | `approve_always` |
| `review` | gate_9 = pass | L3+ | `/retro:run` | process-analyst | `approve_always` |
| `review` | gate_9 = pass | L1, L2 | (cycle complete — `retro` is in `phase_skip_rules`) | — | — |
| `retro` | gate_10 = pass | L3+ | (sprint complete) | — | — |

**Rule TIER-1:** Tier-aware skips are resolved via `_praxis/config.yaml` → `project.phase_skip_rules.{level_N}`. The Engine consults; it never invents skip decisions. `config.yaml` is the single source of truth: where a row in this table appears to disagree with `phase_skip_rules`, the config wins and the row is a defect.

**Tier filters in this table are derived from `phase_skip_rules`, not independent of them.** For reference, the skip sets are:

| Level | Phases skipped | Phases that run |
|---|---|---|
| L0 | discover, validate, architect, design, stories, review, retro | plan, build, test |
| L1 | discover, validate, architect, design, stories, retro | plan, build, test, review |
| L2 | discover, design, retro | plan, validate, architect, stories, build, test, review |
| L3, L4 | — | all ten |

**Rule TIER-2:** When a phase is in `phase_skip_rules` for the active tier, its `phases.{name}.status` is set to `skipped` and the next non-skipped phase is selected from this table.

---

## 3. Gate Verdict Schema

Every gate produces a machine-readable verdict written to `_praxis-output/status.yaml` and emitted by the gate-verdict script (`.gemini/scripts/gate-verdict.{sh,ps1}`).

```yaml
gates:
  gate_{N}:
    status: pass | fail | blocked | unknown
    score: 0-100 | null               # populated for gates 4 (readiness), 8 (coverage)
    blocking_findings: integer        # critical+high count, gates 7/9
    last_run: "{ISO-8601}"
    reasons:                          # machine-readable failure codes
      - code: "<from reason-code list below>"
        detail: "<human-readable detail>"
        artifact: "<path to evidence>"
    canvas_drift:                     # populated only when sync-check hook flags drift
      detected: bool
      story_id: "STORY-NNN" | null
      diff_files: ["<paths>"]
```

**Reason-code list** (extend per gate; codes are stable strings, not free text):

| Code | Gate | Meaning |
|---|---|---|
| `EDGE_CASE_MISSING_FROM_SAFEGUARDS` | 7, 8 | Failing test exercises a case not enumerated in canvas Safeguards |
| `OPERATIONS_NOT_IMPLEMENTED` | 7 | Code does not implement an Operations entry from the canvas |
| `SAFEGUARD_VIOLATION` | 7, 9 | Implementation contradicts a Safeguard |
| `CANVAS_DRIFT_REFACTOR` | 7 | Behavior change in source files without paired canvas update |
| `READINESS_BELOW_THRESHOLD` | 4 | `score < architecture_readiness_threshold` |
| `COVERAGE_BELOW_THRESHOLD` | 8 | `coverage < test_coverage.lines/branches` |
| `CRITICAL_OR_HIGH_FINDINGS` | 9 | `blocking_findings > 0` |
| `BATCH_LIMIT_EXCEEDED` | 7 | Generated lines > `batch_limits.max_lines_per_invocation` |
| `INPUT_VALIDATION_MISSING` | 7 | Router/controller layer lacks input validation |
| `SECRET_DETECTED` | 7, 9 | Hardcoded credential found |

**Rule VERDICT-1:** A failed gate sets `phases.{current_phase}.status = blocked` and clears `routing.next_command` until the verdict transitions to `pass`. The Engine does not advance past a blocked phase.

---

## 4. Sync-not-Handoff Routing (SPDD)

The single highest-leverage rule. Routes the system to fix prompts before code, eliminating iterative code-patching for missing requirements.

### Rule SYNC-1 — Logic Correction (Canvas → Code)

**Trigger:** `gates.gate_{7|8}.status = fail` AND any reason in `{EDGE_CASE_MISSING_FROM_SAFEGUARDS, OPERATIONS_NOT_IMPLEMENTED, SAFEGUARD_VIOLATION}`.

**Action:** Engine routes to `/spdd:prompt-update {story-id}`. The developer agent is **forbidden** from patching code in place to address these reasons.

**Procedure:**
1. Scrum Master agent updates the canvas (Operations and/or Safeguards). Tier-resolved location per `helpers.md#canvas-location-resolution`.
2. Canvas-audit hook writes a `canvas_events` entry: `event: updated`, `sync_direction: SYNC-1`, `trigger: gate-{7|8}-fail`, `gate_context.reason_code: <code>`.
3. Engine re-invokes Gate 6 against the updated canvas (HITL approval re-required).
4. On Gate 6 pass, Engine re-enters `/build:story {story-id}` to regenerate from the corrected canvas.

**Rationale:** Token cost of patching is consistently 5–10× the cost of regenerating from a corrected canvas. See SPDD: "When reality diverges, fix the prompt first — then update the code."

### Rule SYNC-2 — Refactor (Code → Canvas)

**Trigger:** Non-behavioral change to a file mapped in canvas Structure (rename, extract method, magic-number-to-constant) without a paired canvas update.

**Action:** Refactor PR **fails Gate 7** until `/spdd:sync` runs and the canvas Structure section reflects the change. Operations and Safeguards must NOT be modified by `/spdd:sync` — those are behavior-bearing and require a SYNC-1 path.

**Procedure:**
1. Code Reviewer agent (Canvas-Code Sync dimension) detects drift OR the `sync-check` hook flags it.
2. User invokes `/spdd:sync {story-id}`.
3. Canvas Structure section is updated; canvas-audit hook writes `event: synced`, `sync_direction: SYNC-2`.
4. Gate 7 is re-run; passes.

---

## 5. Status Update Protocol

After every workflow command and gate:

1. Engine writes verdict block (§3) to `status.yaml` under `gates.gate_{N}`.
2. Engine sets `phases.{current}.status` per the verdict.
3. Engine sets `routing.next_command` from §2 lookup.
4. Engine appends an audit entry to `_praxis-output/audit/session-{date}.yaml`.
5. **The agent computes the verdict; it does not own the write.** It invokes the gate-verdict
   script, which owns the write format, the phase-status side effect and the metric increment.
   See `helpers.md#gate-verdict-schema` → Rule VERDICT-WRITE-1. Steps 1 and 3 are performed by
   the script and by `/status` respectively; step 4 by the audit hook.

For status update payload format see `helpers.md#status-update-protocol`.

---

## 6. Agent Dispatch Contract

When the Engine selects `(next_command, agent, approval_mode)`:

- The TOML command file at `.gemini/commands/{path}.toml` is invoked.
- The command's prompt body loads ONLY the specific agent definition + workflow + helpers needed for that phase. No "all agents" loading.
- Approval mode is set per the table in §2 (or per-command override in TOML metadata).
- The command writes its output artifacts to the path defined in `helpers.md#artifact-naming`.
- The command terminates without recommending the next phase. The Engine — not the agent — decides what runs next via §2.

**Rule DISPATCH-1:** Agents do not call other agents. If a workflow needs another agent's output, it reads the artifact from the artifact chain, not by invocation.

**Rule DISPATCH-2:** A subagent receives artifacts and returns artifacts. It never receives conversation history, and never returns a routing decision. The execution mode — `inline` or `delegated` — is a column of the transition table, not a choice the model makes.

DISPATCH-1 forbids agents *negotiating* with each other; DISPATCH-2 governs how the Engine *delegates* to one. Producing phases run inline because production accumulates state. Judging and verifying phases run delegated, in a clean context, because a judge that inherited the producer's reasoning inherited its conclusions too. See `docs/design/harness-adapters.md` § Execution modes.

---

## 7. HITL Gate Anchors

The State Engine preserves all current Human-in-the-Loop checkpoints. Specifically:

- Phase 6 (Stories): canvas approval is the **binding** approval per SPDD's "Iterative Review" principle. No code generation runs against an unapproved canvas. Approval is recorded in the canvas frontmatter as `approved_by` + `approved_at` (timestamp). See `definition-of-ready.md`.
- All `approve_always` rows in §2: the user confirms before the agent writes artifacts.
- Anti-regression baseline: full test suite must pass before Gate 7 runs (Phase 7 Step 0). Engine blocks `/build:story` if baseline is red.

---

## 8. Extension Points

The Builder agent (`_praxis/agents/builder.md`) extends the Engine by:

1. Adding rows to §2 (new phase transitions for new workflows).
2. Adding reason codes to §3 (new gate failure modes).
3. Never by writing a new "orchestrator agent" or persona-level dispatcher.

---

## See also

- `_praxis/helpers.md#gate-protocol` — gate-protocol primitives
- `_praxis/helpers.md#status-update-protocol` — exact status.yaml write format
- `_praxis/helpers.md#canvas-location-resolution` — tier → canvas-path lookup
- `_praxis/config.yaml` → `project.phase_skip_rules`, `gates`, `canvas_health`
- `.gemini/scripts/gate-verdict.{sh,ps1}` — verdict-writer reference implementation
- `.gemini/scripts/sync-check.{sh,ps1}` — canvas-drift detector
- `.gemini/scripts/audit-canvas.{sh,ps1}` — canvas-event audit writer
