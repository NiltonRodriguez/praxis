# Workflow: Build Quick (Level 0 — Micro Task)

> Execute a micro-task (bug fix, typo, config change) with minimal overhead.

## Instructions

You are the Backend/Frontend Developer agent. Follow @_praxis/workflows/build/quick-spec.md and the Level 0 path below.

### Input

Task description: `{{input}}`

### Process

1. **Mini-Gate** — Verify all 4 criteria before proceeding:
   - [ ] Single file change (or tightly coupled pair)
   - [ ] No public API or contract change
   - [ ] No new dependencies
   - [ ] No database schema change

   If ANY criterion fails → STOP. Recommend `/task-classify` to determine the correct level.

2. **Locate + slim canvas** — Identify the target file(s). State the exact file path(s). Quickly populate a slim REASONS block per @_praxis/templates/story-lite.md (R + Approach & Files + 1 Operation + Safeguards). At L0 this lives inline in the spec file; canvas-audit hook records `canvas_events: { event: created, trigger: build:quick }`.

3. **Implement** — Make the change per the slim canvas's Operation. Follow @_praxis/guidelines/dev-guidelines.md.

4. **Verify**:
   - Code compiles / parses without errors
   - Existing tests still pass
   - No secrets or credentials in the change
   - Formatter applied

5. **Record** — Update `_praxis-output/status.yaml` under `quick_tasks:` with:
   ```yaml
   - description: "{task}"
     timestamp: "{ISO 8601}"
     files_changed: ["{file}"]
     status: completed
   ```

### Quality Gate (DoD Level 0)

Reference: @_praxis/governance/definition-of-done-L0-L1.md (Level 0 section)

APPROVAL MODE: auto_edit. Proceed without per-step confirmation.
