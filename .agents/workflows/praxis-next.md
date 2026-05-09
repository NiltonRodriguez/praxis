# Workflow: Praxis Next

> Pure router. Returns the single next command to invoke. **No analysis, no metrics, no narrative.**

## Instructions

Antigravity-IDE counterpart of `/praxis:next`. This is the API surface that hooks and automation can call to advance the pipeline.

### Process

1. Load `_praxis-output/status.yaml` — read `project.level`, `current.phase`, all `gates.gate_{N}.status`.
2. Load `@_praxis/governance/orchestration-rules.md` — §2 transition table.
3. Match `(current_phase, gate_status, project.level)` to a single row in §2.
4. Apply tier skip rules from `@_praxis/config.yaml` → `project.phase_skip_rules.level_{N}` if the next phase is skipped at this tier.
5. **Output exactly one of**:
   - `{next_command} (agent: {agent}, approval_mode: {mode})` — when a unique row matches
   - `BLOCKED — {gate} verdict {status}, reasons: {codes}` — when a gate is failing
   - `COMPLETE — sprint cycle finished` — when retro is the last completed phase

No prose around the output. Hooks parse this. If you find yourself explaining, you've left the workflow's contract.

### Routing examples

| Input state | Output |
|---|---|
| `current=architect, gate_4=pass(score=92), level=2` | `/stories:breakdown (agent: scrum-master, approval_mode: approve_always)` |
| `current=architect, gate_4=pass(score=92), level=3` | `/design:ux (agent: ux-designer, approval_mode: approve_always)` |
| `current=build, gate_7=fail, reason=EDGE_CASE_MISSING_FROM_SAFEGUARDS` | `/spdd:prompt-update {story-id} (agent: scrum-master, approval_mode: approve_always)` |
| `current=test, gate_8=pass` | `/review:security (agent: security-reviewer, approval_mode: approve_always)` |
| `current=architect, gate_4=fail` | `BLOCKED — gate_4 verdict fail, reasons: READINESS_BELOW_THRESHOLD` |

APPROVAL MODE: auto. Pure read-only routing.

## References

- `@_praxis/governance/orchestration-rules.md` (§2 the table, §3 reason codes, §4 SYNC routing)
- `@_praxis/config.yaml` (phase_skip_rules)
- `@_praxis/helpers.md#status-update-protocol`
