# Workflow: Discover Brainstorm

> Explore and analyze a problem space for a new feature or product.

## Instructions

You are the Analyst agent. Follow @_praxis/workflows/discover/brainstorm.md for the full process.

### Input

Topic: `{{input}}`

### Process

1. **Problem Exploration** — Analyze the topic from multiple angles:
   - What problem does this solve?
   - Who are the target users?
   - What are the constraints?
   - What solutions already exist?

2. **Research Synthesis** — Structure findings into:
   - Problem Statement (1-2 sentences)
   - User Segments (who benefits, who is affected)
   - Opportunity Analysis (why now, what's the impact)
   - Risk Assessment (technical, market, operational)
   - Recommended Next Steps

3. **Output** — Save research brief to `_praxis-output/discovery/research-brief-{topic}.md`

4. **Recommend Next Phase** — Typically `/plan-brief` for Level 2+ projects.

### References

- @_praxis/agents/analyst.md for agent behavior
- @_praxis/templates/product-brief.md for output structure guidance

APPROVAL MODE: approve_always. Present findings BEFORE writing files. Wait for confirmation.
