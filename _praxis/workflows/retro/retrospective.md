# Workflow: Sprint Retrospective

**Phase**: Retro (Phase 10)
**Agent**: Process Analyst
**Command**: `/retro:run`

## Purpose
Capture learnings from a sprint with three outputs: the standard retrospective, course-correction recommendations, and a **canvas-churn report** surfacing abstraction-quality trends from SPDD canvas events.

## Input
- `_praxis-output/stories/sprint-plan.yaml`
- `_praxis-output/reviews/*.md` (review reports)
- `_praxis-output/status.yaml`
- `_praxis-output/audit/session-*.yaml` (canvas_events: blocks for the sprint window)

## Output
- `_praxis-output/retro/retro-sprint-{N}.md`
- `_praxis-output/retro/course-correction-{N}.md`
- `_praxis-output/retro/canvas-churn-{N}.md`

## Steps

### 1. Gather Metrics
From status.yaml and sprint plan:
- Stories planned vs. completed
- Velocity (story points/effort completed)
- Gates passed vs. failed (and retry count)
- Average cycle time per story

From review reports:
- Security findings trend (increasing/decreasing)
- Code review findings by category
- Accessibility findings count
- Test coverage achieved

### 2. What Went Well
Identify positive patterns:
- Phases that passed gates on first attempt
- Clean implementations (low review findings)
- Areas where the process worked smoothly
- Effective tool usage

### 3. What Could Be Improved
Identify friction points:
- Phases that required multiple gate attempts
- Common review findings (recurring issues)
- Process bottlenecks
- Context loading issues
- Story estimation accuracy

### 4. Action Items
For each improvement area:
- Specific action to take
- Owner (team member or agent)
- Definition of done for the action
- Priority (do now / next sprint / backlog)

### 5. Process Adjustments
Based on findings, recommend:
- Workflow modifications (add/remove steps)
- Guideline updates (new coding standards)
- Template improvements
- Context file updates

### 6. Compute Canvas-Churn Metrics
Per `@_praxis/agents/process-analyst.md` § Canvas-Churn Metrics. Aggregate from `canvas_events:` blocks across the sprint window:
- Per-story: `canvas_updates_count`, `sync_events_count`, `gate_triggered_updates`, `sections_volatility`, `time_to_first_pass`.
- Per-sprint: `mean_canvas_updates_per_story`, `high_churn_stories`, `safeguards_late_addition_rate`, `sync_1_to_sync_2_ratio`.

### 7. Write the three retro outputs
1. **Retrospective** — `_praxis-output/retro/retro-sprint-{N}.md` using `@_praxis/templates/retrospective.md`. Standard sprint retro (what went well / improve / action items / metrics).
2. **Course Correction** — `_praxis-output/retro/course-correction-{N}.md`. Sprint plan adjustment recommendations with quantitative justification.
3. **Canvas Churn Report** — `_praxis-output/retro/canvas-churn-{N}.md` per the format in `process-analyst.md`. MUST include: summary, high-churn story table, section heatmap, "Patterns to Surface to Scrum Master" (consumed JIT by next sprint's `/stories:breakdown`), recommendations.

### 8. Gate 10 Verdict (per `@_praxis/helpers.md#gate-verdict-schema`)
- All three outputs created.
- Metrics included in retrospective.
- Action items assigned with owners.
- Canvas-churn report computed from real `canvas_events:` (not placeholders).
