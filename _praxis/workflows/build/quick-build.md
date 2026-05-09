# Workflow: Quick Build (Level 0)

**Phase**: Build (Phase 7)
**Agent**: Backend Developer or Frontend Developer (auto-selected by task type)
**Command**: `/build:quick {description}`

## Purpose

The Level 0 implementation workflow — the simplest path for micro-tasks (bug fixes, hotfixes, typo corrections). The developer generates a lightweight spec (story-lite), identifies the blast radius, **presents the plan to the user for confirmation**, then makes the minimal change needed, verifies the full project test suite passes, and marks complete.

> **Safe by Design**: Even the smallest change is planned, traced, and confirmed by the human before any code is written.

---

## Inputs

- User description of the change
- `_praxis/templates/story-lite.md` — lightweight spec template
- `_praxis/governance/definition-of-done-L0-L1.md` — L0 completion criteria
- `_praxis/governance/definition-of-ready-L0-L1.md` — L0 readiness criteria
- `_praxis/guidelines/dev-guidelines.md` — coding standards
- `_praxis-output/project-context.md` — project conventions

## Outputs

- `.gemini/specs/SPEC-{NNN}.md` — lightweight spec (archived)
- Source code changes (1 file typically)
- Updated `_praxis-output/status.yaml`

---

## Steps

### Step 0 — Validate DoR Level 0

Verify against `definition-of-ready-L0-L1.md` Level 0 criteria:
- ≤ 1 file affected
- Clear purpose (1 sentence)
- No public contract change (no API, schema, or shared interface modification)

**If DoR FAILS** → STOP. Explain which criteria failed. Recommend `/build:spec` (Level 1) if ≤3 files, or `/plan:brief` (Level 2) if scope is larger.
**If DoR PASSES** → proceed to Step 1.

### Step 1 — Plan: Lightweight Spec & Blast Radius

> **HITL Gate**: The user MUST confirm the plan before implementation proceeds.

1. **Determine next spec number**: List files in `.gemini/specs/` to find the highest `SPEC-NNN` number. Next = highest + 1 (zero-padded to 3 digits). If no specs exist, start at `SPEC-001`.
2. **Read the user's description** and locate the affected file.
3. **Read existing code** in the affected area to understand context.
4. **Identify affected dependencies** (blast radius): which files import or depend on the affected file. Read existing test files for the affected module (if they exist).
5. **Generate the lightweight spec** using the `story-lite.md` template (slim REASONS — Level 0 sections):
   - Fill: title, **R** (what + why + 1 AC), **E** (entity touched, optional at L0), **Approach & Files** (1 file max + pattern fit + dependents), **O** (1 Operation per touched function), **Safeguards** (security quick-check + 1 edge case if applicable), verification command.
   - Set status to `draft`.
   - Save to `.gemini/specs/SPEC-{NNN}.md`.
   - Canvas-audit hook will write a `canvas_events: { event: created, trigger: build:quick }` entry once approved.
6. **Present to the user**:
   - What will change (file + description)
   - Blast radius (affected dependencies)
   - Proposed approach (how the fix will be implemented)
   - Any risks or considerations identified
7. **WAIT for user confirmation** before proceeding to Step 2.
   - If the user rejects or requests changes → update the spec and re-present.
   - If the user approves → set spec status to `in_progress` and proceed.

### Step 2 — Run Full Test Suite Baseline

Before making any changes, run the full project test suite:
- All tests must pass **before** coding begins
- If any tests fail before your change: STOP. Report pre-existing failures. Do NOT proceed — you cannot build on broken ground.
- Record baseline: `{total_tests} tests, {pass_count} passing`

### Step 3 — Implement

- Make the minimal change needed
- Follow dev guidelines: @_praxis/guidelines/dev-guidelines.md
- Max 500 lines. If more needed, stop and recommend `/build:spec` instead
- Recommend commit: `git commit -m "fix({scope}): SPEC-{NNN} — {description}"`

### Step 4 — Run Full Test Suite

Run the **full project test suite** (not just affected scope):
- Compare against Step 2 baseline
- All tests that passed before must still pass
- Any newly-failing test = regression caused by this change → FIX before proceeding

### Step 5 — DoD Level 0 Check

Verify against `definition-of-done-L0-L1.md` Level 0 criteria:
- [ ] Code compiles / interprets without errors
- [ ] Formatter passes
- [ ] **Full project test suite passes** (all existing tests still pass)
- [ ] No hardcoded secrets, tokens, or credentials
- [ ] User input is validated/sanitized — no eval/exec with user data
- [ ] No sensitive data in error messages or logs
- [ ] No unbounded queries — data access uses pagination or explicit limits
- [ ] Spec archived (status: `completed`) in `.gemini/specs/`

**If DoD FAILS** → Report specific failures with remediation instructions. Do NOT mark as complete.

### Step 6 — Archive and Update Status

- Update spec status to `completed`
- Update `_praxis-output/status.yaml`:
  ```yaml
  specs:
    - id: SPEC-{NNN}
      title: "{title}"
      status: completed
      completed_at: "{ISO-8601}"
  ```
- Report: change complete, full test suite green, DoD Level 0 satisfied

---

## Escalation Check

During Step 1 (Plan) or Step 3 (Implement), if any of these are true, STOP and escalate:
- More than 1 file needs modification
- A public API contract or database schema must change
- A new external dependency is required
- Estimated changes exceed 500 lines

Escalation: Recommend `/build:spec` (Level 1) with the accumulated context. If scope exceeds Level 1 (>3 files), recommend `/plan:brief` (Level 2).
