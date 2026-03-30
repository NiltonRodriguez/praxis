# Workflow: Sprint Retrospective

**Phase**: Retro (Phase 10)
**Agent**: Orchestrator
**Command**: `/retro:run`

## Purpose
Capture learnings from a sprint — what went well, what to improve, action items — with measurable metrics from the development cycle.

## Input
- `_praxis-output/stories/sprint-plan.yaml`
- `_praxis-output/reviews/*.md` (review reports)
- `_praxis-output/status.yaml`

## Output
- `_praxis-output/retro/retro-sprint-{N}.md`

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

### 6. Write Retrospective
Use template: @_praxis/templates/retrospective.md
Output to: `_praxis-output/retro/retro-sprint-{N}.md`

### 7. Gate 10 Check
- Retrospective created: YES/NO
- Metrics included: YES/NO
- Action items assigned: YES/NO
