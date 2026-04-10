# Workflow: Quick Build (Level 0)

**Phase**: Build (Phase 7)
**Agent**: Backend Developer or Frontend Developer (auto-selected by task type)
**Command**: `/build:quick {description}`

## Purpose

The Level 0 implementation workflow — the simplest path for micro-tasks (bug fixes, hotfixes, typo corrections). No spec file is generated. The developer makes the minimal change needed, verifies the full project test suite passes, and marks complete.

---

## Inputs

- User description of the change
- `_praxis/governance/definition-of-done-L0-L1.md` — L0 completion criteria
- `_praxis/guidelines/dev-guidelines.md` — coding standards
- `_praxis-output/project-context.md` — project conventions

## Outputs

- Source code changes (1 file typically)
- Updated `_praxis-output/status.yaml`

---

## Steps

### Step 1 — Run Full Test Suite Baseline

Before making any changes, run the full project test suite:
- All tests must pass **before** coding begins
- If any tests fail before your change: STOP. Report pre-existing failures. Do NOT proceed — you cannot build on broken ground.
- Record baseline: `{total_tests} tests, {pass_count} passing`

### Step 2 — Understand the Change

- Read the user's description
- Locate the affected file(s)
- Read existing code in the affected area to understand context and dependencies
- Read existing test files for the affected module (if they exist)

### Step 3 — Implement

- Make the minimal change needed
- Follow dev guidelines: @_praxis/guidelines/dev-guidelines.md
- Max 500 lines. If more needed, stop and recommend `/build:spec` instead
- Recommend commit: `git commit -m "fix({scope}): {description}"`

### Step 4 — Run Full Test Suite

Run the **full project test suite** (not just affected scope):
- Compare against Step 1 baseline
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

**If DoD FAILS** → Report specific failures with remediation instructions. Do NOT mark as complete.

### Step 6 — Update Status

- Update `_praxis-output/status.yaml`
- Report: change complete, full test suite green, DoD Level 0 satisfied
