# Workflow: Course Correction

**Phase**: Retro (Phase 10)
**Agent**: Process Analyst
**Command**: `/retro:course-correct`

## Purpose
Analyze current sprint progress and recommend scope adjustments — deferring, splitting, or re-prioritizing stories — when the sprint is off track. Includes canvas-churn-driven flags (high-churn stories indicate abstraction debt).

## Input
- `_praxis-output/stories/sprint-plan.yaml`
- `_praxis-output/status.yaml`
- `_praxis-output/audit/session-*.yaml` (canvas_events: for current sprint)
- All story files in `_praxis-output/stories/epics/`

## Output
- `_praxis-output/retro/course-correction-{N}.md` (recommendations only — does NOT edit sprint-plan.yaml directly; that's the Scrum Master's surface)

## Steps

### 1. Analyze Progress
- Stories completed vs. planned at this point in the sprint
- Stories in progress (started but not finished)
- Stories not started
- Blocked stories and their blockers

### 2. Identify At-Risk Stories
A story is at risk if:
- Started but making slow progress (estimated effort significantly exceeded).
- Blocked by external dependency.
- Dependencies not yet complete.
- Scope discovered to be larger than estimated.
- **`canvas_updates_count > config.canvas_health.high_churn_threshold`** — high churn indicates the canvas was under-specified at story creation; signals abstraction debt.
- **`gate_triggered_updates / canvas_updates_count > 0.5`** — most updates were reactive (Gate 7/8 fail) rather than proactive refinement; the story needs re-templating, not just continuation.

### 3. Recommend Adjustments

**Stories to defer** (move to next sprint):
- Could-have stories when Must/Should items are at risk
- Won't-have stories that crept into the sprint
- Stories blocked by unresolvable dependencies

**Stories to split**:
- Stories discovered to be XL (should have been split earlier)
- Stories where partial delivery is valuable
- Recommend specific split points

**Priority changes**:
- Elevate items based on new learning
- Demote items that are less critical than initially thought
- Re-sequence based on updated dependencies

### 4. Update Sprint Plan
- Move deferred stories to a "backlog" section
- Add split story fragments
- Update priorities
- Recalculate remaining effort

### 5. Report
- Original plan: N stories, estimated effort
- Current status: N completed, N in progress, N not started
- Adjustments: N deferred, N split, N re-prioritized
- Revised forecast: N stories expected to complete this sprint
