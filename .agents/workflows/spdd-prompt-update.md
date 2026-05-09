# Workflow: SPDD Prompt Update (SYNC-1)

> Update the REASONS Canvas after a Gate 7/8 fail surfaced a missing edge case, missing Operation, or Safeguard violation. **Code is NOT patched** — the canvas is updated and code is regenerated.

## Instructions

You are the Scrum Master agent. Follow `@_praxis/agents/scrum-master.md` § "Workflow: Canvas Update" for the full process.

### Triggered by

- State Engine routes here after Gate 7 or Gate 8 fails with reason in `{EDGE_CASE_MISSING_FROM_SAFEGUARDS, OPERATIONS_NOT_IMPLEMENTED, SAFEGUARD_VIOLATION}`. See `@_praxis/governance/orchestration-rules.md` §4 Rule SYNC-1.

### Process

1. Read the failing gate verdict from `_praxis-output/status.yaml.gates.gate_{7|8}` — note the `reasons[*].code` and `gate_context.reason_code`.
2. Resolve the canvas via `@_praxis/helpers.md#canvas-location-resolution`.
3. Update ONLY the REASONS sections referenced by the failure:
   - `EDGE_CASE_MISSING_FROM_SAFEGUARDS` → §Safeguards (add edge case row + error code)
   - `OPERATIONS_NOT_IMPLEMENTED` → §O (add or refine the missing Operation)
   - `SAFEGUARD_VIOLATION` → §Safeguards (clarify the limit), possibly §O (correct the strategy)
4. Bump `canvas_version` in frontmatter. Set `last_sync_direction: SYNC-1`. Update `last_updated_at`.
5. **HITL re-approval required.** Update `approved_by`, `approved_at`. Without re-approval the State Engine will not re-enter `/build:story`.
6. Canvas-audit hook writes `canvas_events: { event: updated, sync_direction: SYNC-1, trigger: gate-{N}-fail, gate_context.reason_code: <code> }`.
7. State Engine re-routes to `/build:story {story-id}`. **The agent does not patch code in place.**

APPROVAL MODE: approve_always — every canvas update requires HITL.

## Forbidden

- Editing source code in this workflow.
- Editing canvas sections unrelated to the failure reason.
- Skipping re-approval.

## References

- `@_praxis/agents/scrum-master.md`
- `@_praxis/governance/orchestration-rules.md` (§4 Rule SYNC-1)
- `@_praxis/helpers.md#canvas-location-resolution`
- `@_praxis/helpers.md#canvas-events`
