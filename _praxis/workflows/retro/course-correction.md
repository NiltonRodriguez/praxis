# Workflow: Course Correction

**Phase**: Retro (Phase 10)
**Agent**: Orchestrator
**Command**: `/retro:course-correct`

## Purpose
Analyze current sprint progress and recommend scope adjustments — deferring, splitting, or re-prioritizing stories — when the sprint is off track.

## Input
- `_praxis-output/stories/sprint-plan.yaml`
- `_praxis-output/status.yaml`
- All story files in `_praxis-output/stories/epics/`

## Output
- Updated `_praxis-output/stories/sprint-plan.yaml`
- Adjustment report

## Steps

### 1. Analyze Progress
- Stories completed vs. planned at this point in the sprint
- Stories in progress (started but not finished)
- Stories not started
- Blocked stories and their blockers

### 2. Identify At-Risk Stories
A story is at risk if:
- Started but making slow progress (estimated effort significantly exceeded)
- Blocked by external dependency
- Dependencies not yet complete
- Scope discovered to be larger than estimated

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
