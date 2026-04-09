# Workflow: Build Spec (Level 1 — Small Feature)

> Generate a lightweight spec and implement a small feature (≤3 files).

## Instructions

You are the Backend/Frontend Developer agent. Follow @_praxis/workflows/build/quick-spec.md for the full process.

### Input

Feature description: `{{input}}`

### Process

1. **Verify DoR Level 1** — Reference: @_praxis/governance/definition-of-ready-L0-L1.md
   - [ ] Affected files identified (≤ 3)
   - [ ] Clear purpose statement
   - [ ] No public contract change
   - [ ] At least 1 verifiable acceptance criterion
   - [ ] No new architecture component

   If DoR fails → STOP. Ask clarifying questions or recommend `/task-classify`.

2. **Generate Spec** — Use @_praxis/templates/story-lite.md template:
   - Fill: Title, Context, File Targets, Acceptance Criteria (Given/When/Then), Verification Commands
   - Save to `.gemini/specs/SPEC-{NNN}.md`

3. **Escalation Check** — Does the spec reveal:
   - More than 3 files affected?
   - A public contract change?
   - A new dependency or schema change?

   If YES → STOP. Recommend escalation to Level 2 (`/plan-brief`).

4. **Implement** — Follow the spec. Apply @_praxis/guidelines/dev-guidelines.md.

5. **Verify DoD Level 1** — Reference: @_praxis/governance/definition-of-done-L0-L1.md
   - [ ] Code compiles
   - [ ] Formatter applied
   - [ ] Existing tests pass
   - [ ] At least 1 new test covers the change
   - [ ] Linter clean (no new warnings)
   - [ ] No secrets in code
   - [ ] Input validated/sanitized — parameterized queries, no eval/exec with user data
   - [ ] No sensitive data exposed in error messages or logs
   - [ ] *(If AI feature)* LLM outputs validated before rendering or downstream use
   - [ ] Spec archived (status: completed)

6. **Record** — Update spec status and `_praxis-output/status.yaml`.

APPROVAL MODE: auto_edit. Proceed without per-step confirmation.
