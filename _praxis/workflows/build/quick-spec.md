# Workflow: Quick Spec (Level 1)

> **Phase**: Build
> **Agent**: Backend Developer or Frontend Developer (auto-selected by task type)
> **Command**: `/build:spec {description}`

## Purpose

The Level 1 implementation workflow — the middle path between `/build:quick` (Level 0, lightweight spec) and `/build:story` (Level 2+, full spec). Generates a lightweight spec, validates it against Level 1 DoR, implements, and verifies against Level 1 DoD.

---

## Inputs

- `_praxis/templates/story-lite.md` — lightweight spec template
- `_praxis/governance/definition-of-ready-L0-L1.md` — L1 readiness criteria
- `_praxis/governance/definition-of-done-L0-L1.md` — L1 completion criteria
- `_praxis/guidelines/dev-guidelines.md` — coding standards
- `_praxis-output/project-context.md` — project conventions

## Outputs

- `.gemini/specs/SPEC-{NNN}.md` — lightweight spec (archived)
- Source code changes
- Updated `_praxis-output/status.yaml`

---

## Steps

### Step 1 — Determine Next Spec Number

List files in `.gemini/specs/` to find the highest `SPEC-NNN` number.
- Next = highest + 1 (zero-padded to 3 digits)
- If no specs exist, start at `SPEC-001`

### Step 2 — Generate Lightweight Spec

Use the `story-lite.md` template to create the spec:
- Fill slim REASONS sections per `_praxis/templates/story-lite.md`:
  - **R** — what + why + 1-3 AC
  - **E** — entities/fields touched (skip if pure config/style change)
  - **Approach & Files** — pattern fit + ≤3 file rows + dependents
  - **O** — 1 Operation per touched function (callable signature + steps)
  - **N** — inherited from project Norms (no per-spec list at this tier)
  - **Safeguards** — security quick-check + 1-2 edge cases
- Set status to `draft`
- Save to `.gemini/specs/SPEC-{NNN}.md`
- Canvas-audit hook writes `canvas_events: { event: created, trigger: build:spec }` once approved.

### Step 3 — DoR Level 1 Check

Verify against `definition-of-ready-L0-L1.md` Level 1 criteria:
- ≤ 3 files affected
- Clear purpose in 1-2 sentences
- No public contract change
- Files identified
- At least 1 verifiable AC

**If DoR FAILS** → STOP. Report which criteria failed. Do NOT implement.
**If scope exceeds Level 1** → STOP. Recommend: `/plan:brief` instead.

### Step 4 — Run Full Test Suite Baseline

Run the **full project test suite** before writing any code.

- If all tests pass → record the count (e.g., "142 tests passed") and proceed
- If any tests fail → **STOP. Do NOT proceed.** Report the pre-existing failures to the user. The baseline must be green before implementation begins.

This step prevents building on a broken foundation and ensures any newly-failing test after implementation is a real regression caused by the change.

### Step 5 — Implement

- Update spec status to `in_progress`
- Make the minimal changes needed following dev guidelines
- Max 500 lines. If more needed, stop and inform the user
- After each logical unit, recommend: `git commit -m "feat({scope}): SPEC-{NNN} — {description}"`

### Step 6 — DoD Level 1 Check

Verify against `definition-of-done-L0-L1.md` Level 1 criteria:
- Code compiles
- Formatter passes
- **Full project test suite passes** (all existing tests still pass — not just affected scope)
- No hardcoded secrets
- At least 1 test covers the change
- Linter clean
- Input validated/sanitized — parameterized queries, no eval/exec with user data
- No sensitive data in error messages or logs
- *(If AI feature)* LLM outputs validated before rendering or downstream use
- Efficient patterns used (no polling where events available; caching for repeated reads)
- Spec archived (status: completed)

**If DoD FAILS** → Report specific failures with remediation instructions.

### Step 7 — Archive and Update Status

- Update spec status to `completed`
- Update `_praxis-output/status.yaml`:
  ```yaml
  specs:
    - id: SPEC-{NNN}
      title: "{title}"
      status: completed
      completed_at: "{ISO-8601}"
  ```
- Recommend: `/test:generate {scope}` if additional test coverage desired

---

## Escalation Check

After Step 3, if any of these are true, STOP and escalate:
- More than 3 files need modification
- A public API contract or database schema must change
- A new external dependency is required

Escalation: Recommend `/plan:brief` with the accumulated context.
