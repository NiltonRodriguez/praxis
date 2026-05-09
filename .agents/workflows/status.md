# Workflow: Project Status

> Report current project state via State Engine table lookup. **No LLM in routing decisions.**

## Instructions

This workflow is the Antigravity-IDE counterpart of `/status`. The State Engine — defined in `@_praxis/governance/orchestration-rules.md` — owns routing. The agent only reads state and reports the verdict.

### Process

1. **Read state files**:
   - `_praxis-output/status.yaml` — phase status, gate verdicts, routing.next_command
   - `.gemini/specs/` — any in-progress lightweight specs (Level 0-1)

2. **Read the rulebook**:
   - `@_praxis/governance/orchestration-rules.md` — authoritative routing logic (§2 transition table, §3 verdict schema, §4 SYNC rules)

3. **Context health check** — verify these files exist and are non-empty:
   - `GEMINI.md` (or `AGENTS.md`)
   - `_praxis/governance/golden-rules.md`
   - `_praxis/governance/orchestration-rules.md`
   - `_praxis/helpers.md`
   - `_praxis/config.yaml`

4. **Verify phase progress** by scanning `_praxis-output/` directories. Update `status.yaml.phases.{name}.status` if state has diverged from actual files.

5. **Compute next command** — apply §2 of `orchestration-rules.md` as a TABLE LOOKUP using `(current.phase, gates.gate_{N}.status, project.level)`. **Do not narrate or judge.** Output the matched row's `next_command + agent + approval_mode`.

6. **Report format**:
   ```
   PROJECT STATUS
   ==============
   Project: {name}
   Level: {N} — {level_name}
   Current Phase: {phase}

   Phase Progress:
     ✓ Phase completed (N artifacts)
     ○ Phase not started

   Gate Verdicts:
     gate_4: pass (score: 92)
     gate_6: pass (canvas approved by {name} at {ts})
     gate_7: blocked — reason: EDGE_CASE_MISSING_FROM_SAFEGUARDS

   Quick Tasks: {count} completed
   Active Specs: {count} in progress
   Active Canvases: {count} (mode: {embedded|linked|slim})

   STATE ENGINE → NEXT COMMAND: {command} ({agent}, {approval_mode})
     ↳ Matched rule: orchestration-rules.md §2 row "{from} → {gate} → {to}"
   ```

APPROVAL MODE: approve_always. This is a read-only workflow — no file writes other than the State Engine's status.yaml updates via the gate-verdict script.

## References

- `@_praxis/governance/orchestration-rules.md` — the rulebook
- `@_praxis/helpers.md#status-update-protocol`
- `@_praxis/agents/process-analyst.md` (Phase 10 owner — but does not route)
