# Course Correction — Sprint {N}

**Date**: {YYYY-MM-DD}
**Author**: Process Analyst
**Sprint window**: {start date} — {end date}
**Command**: `/retro:course-correct`

> Recommendations only. This document does **not** modify `sprint-plan.yaml` — that surface
> belongs to the Scrum Master. Every recommendation below must cite a story ID and, where the
> trigger is canvas churn, the `evt-{ulid}` of the events it derives from.

---

## Progress

| Metric | Planned | Current |
|--------|---------|---------|
| Stories | {N} | {N completed} / {N in progress} / {N not started} |
| Effort | {total} | {consumed} |
| Blocked stories | — | {N} |
| Days elapsed / total | — | {n} / {N} |

---

## At-Risk Stories

A story is at risk when it meets one or more of the triggers below. Thresholds come from
`_praxis/config.yaml` → `canvas_health`.

| Story | Trigger | Evidence | Severity |
|-------|---------|----------|----------|
| {STORY-NNN} | {Effort exceeded / Blocked / Dependency incomplete / Scope larger than estimated} | {artifact path or blocker} | {High/Med/Low} |
| {STORY-NNN} | High churn — `canvas_updates_count` = {n} > `high_churn_threshold` = {t} | {evt-ulid, evt-ulid} | {High/Med/Low} |
| {STORY-NNN} | Reactive churn — `gate_triggered_updates / canvas_updates_count` = {r} > 0.5 | {evt-ulid} | {High/Med/Low} |

**Reading the churn triggers.** High churn means the canvas was under-specified when the story
was created — abstraction debt, not execution failure. A reactive-churn ratio above 0.5 means
most canvas edits were forced by a Gate 7/8 failure rather than chosen during refinement: the
story needs re-templating, not continuation.

---

## Recommended Adjustments

### Defer to next sprint

| Story | Priority | Why |
|-------|----------|-----|
| {STORY-NNN} | {Could / Won't} | {Must/Should items at risk · scope crept in · dependency unresolvable} |

### Split

| Story | Proposed split point | Value of partial delivery |
|-------|---------------------|---------------------------|
| {STORY-NNN} | {Concrete boundary — e.g. "read path only; write path becomes STORY-NNN-b"} | {What ships if only the first half lands} |

### Re-prioritise

| Story | From | To | Why |
|-------|------|----|-----|
| {STORY-NNN} | {Should} | {Must} | {New learning that changed the assessment} |

### Re-template (canvas-churn driven)

| Story | Canvas section driving churn | Action |
|-------|------------------------------|--------|
| {STORY-NNN} | {Safeguards / Operations / Structure} | {Return to `/stories:breakdown` before further build attempts} |

---

## Revised Forecast

| | Before | After |
|---|---|---|
| Stories expected to complete | {N} | {N} |
| Deferred | — | {N} |
| Split into | — | {N} |
| Re-prioritised | — | {N} |

---

## Hand-off

The Scrum Master applies these recommendations to `sprint-plan.yaml`. Recommendations not
applied should be recorded here with a one-line reason, so the next course correction does not
re-propose them blindly.

| Recommendation | Applied | If not, why |
|---|---|---|
| {Defer STORY-NNN} | {yes/no} | {reason} |
