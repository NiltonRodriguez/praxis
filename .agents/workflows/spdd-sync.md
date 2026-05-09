# Workflow: SPDD Sync (SYNC-2)

> Mirror non-behavioral structural changes from code into the REASONS Canvas. **Behavioral changes (§O Operations, §Safeguards) are NEVER touched here** — those go through SYNC-1 with re-approval.

## Instructions

You are the Code Reviewer agent. Follow `@_praxis/agents/code-reviewer.md` § "Workflow: Canvas Sync" for the full process.

### Triggered by

- User invokes `/spdd:sync {story-id}` after a refactor.
- Code Reviewer flags `CANVAS_DRIFT_REFACTOR` during a code review.
- The `sync-check` hook detects drift and recommends this workflow.

### Process

1. Read the diff since the canvas's `last_updated_at` timestamp.
2. Resolve canvas via `@_praxis/helpers.md#canvas-location-resolution`.
3. Detect non-behavioral changes only:
   - Method renames (signature unchanged)
   - Extract method (no new behavior)
   - Magic numbers → named constants
   - File moves within the same layer
4. **Update §S only.** Reflect new file paths, renamed methods, extracted helpers. Behavior-bearing sections (§O Operations, §Safeguards) are NEVER modified by this workflow.
5. Bump `canvas_version`. Set `last_sync_direction: SYNC-2`. Update `last_updated_at`.
6. Canvas-audit hook writes `canvas_events: { event: synced, sync_direction: SYNC-2, trigger: spdd:sync }`.
7. Re-run Gate 7. The refactor PR passes once §S reflects current code.

APPROVAL MODE: auto_edit — structural mirror, no semantic decisions.

## Detection heuristics (what counts as "non-behavioral")

| Change | Is it SYNC-2? |
|---|---|
| Rename `getUser` → `findUser` | Yes (signature + behavior unchanged) |
| Extract helper from a long function | Yes (no new behavior) |
| Replace `42` with `MAX_RETRIES = 42` | Yes (constant only) |
| Move file from `services/` to `domain/services/` | Yes (path only) |
| Add an early return for null input | **NO** — adds error-handling behavior → SYNC-1 |
| Change return type from `User` to `User\|null` | **NO** — contract change → SYNC-1 |
| Replace algorithm with a different one | **NO** — behavior change → SYNC-1 |

When in doubt, route to SYNC-1.

## References

- `@_praxis/agents/code-reviewer.md` (Canvas-Code Sync dimension)
- `@_praxis/governance/orchestration-rules.md` (§4 Rule SYNC-2)
- `@_praxis/helpers.md#canvas-location-resolution`
- `@_praxis/helpers.md#canvas-events`
