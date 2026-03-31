# Workflow: Project Status

> Report current project state, phase progress, and recommended next actions.

## Instructions

You are the Orchestrator agent. Follow @_praxis/agents/orchestrator.md for the full process.

### Process

1. **Read State Files**:
   - `_praxis-output/status.yaml` — current phase, level, progress tracking
   - `.gemini/specs/` — any in-progress lightweight specs (Level 0-1)

2. **Context Health Check** — Verify these files exist and are non-empty:
   - `GEMINI.md` (or `AGENTS.md`)
   - `_praxis/governance/golden-rules.md`
   - `_praxis/helpers.md`
   - `_praxis/config.yaml`

3. **Phase Progress** — Scan `_praxis-output/` directories for artifacts:
   - `discovery/` → Phase 1
   - `planning/` → Phases 2-3
   - `architecture/` → Phase 4
   - `design/` → Phase 5
   - `stories/epics/` → Phase 6
   - `reviews/` → Phase 9
   - `retro/` → Phase 10

4. **Quick Tasks** — Report any `quick_tasks` from `status.yaml`.

5. **Report Format**:
   ```
   PROJECT STATUS
   ==============
   Project: {name}
   Level: {N} — {level_name}
   Current Phase: {phase}
   
   Phase Progress:
     ✓ Phase completed (N artifacts)
     ○ Phase not started
   
   Quick Tasks: {count} completed
   Active Specs: {count} in progress
   
   RECOMMENDED NEXT ACTION: {command and rationale}
   ```

APPROVAL MODE: approve_always. This is a read-only workflow — no file writes.
