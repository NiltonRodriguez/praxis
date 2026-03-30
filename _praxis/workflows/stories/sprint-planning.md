# Workflow: Sprint Planning

**Phase**: Stories (Phase 6)
**Agent**: Scrum Master
**Command**: `/stories:sprint`

## Purpose
Assign estimated stories to sprints based on dependencies, priorities, and effort balance.

## Input
- `_praxis-output/stories/epics/**/*.md` (all story files)

## Output
- `_praxis-output/stories/sprint-plan.yaml`

## Steps

### 1. Read All Stories
Scan `_praxis-output/stories/epics/` for all story files.

### 2. Build Dependency Graph
- Map story dependencies (STORY-001 depends on STORY-003)
- Identify circular dependencies (error — must be resolved)
- Order stories topologically (prerequisites first)

### 3. Assign to Sprints
Rules:
- Prerequisites go in earlier sprints
- Must-have stories have priority over Should/Could
- Balance effort per sprint (avoid overloading one sprint)
- Group related stories in the same sprint when possible

### 4. Write Sprint Plan

```yaml
# _praxis-output/stories/sprint-plan.yaml
project_level: {auto-detected or set}
total_stories: {N}
total_sprints: {N}

sprints:
  sprint_1:
    goal: "{Primary objective of this sprint}"
    stories:
      - id: STORY-001
        title: "{Story title}"
        effort: "S"
        priority: "Must"
      - id: STORY-002
        title: "{Story title}"
        effort: "M"
        priority: "Must"
    total_effort: "{Sum}"
    
  sprint_2:
    goal: "{Primary objective of this sprint}"
    stories:
      - id: STORY-003
        title: "{Story title}"
        effort: "M"
        priority: "Should"
    total_effort: "{Sum}"
```

### 5. Gate 6 Check
- All requirements traced to stories: YES/NO
- All stories estimated: YES/NO
- Sprint plan created: YES/NO
- No circular dependencies: YES/NO
- Dependencies respected in sprint ordering: YES/NO

### 6. Recommend Next Step
- "Start Sprint 1 with: `/build:story STORY-001`"
