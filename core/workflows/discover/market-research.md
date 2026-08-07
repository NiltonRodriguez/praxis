# Workflow: Market Research

**Phase**: Discover (Phase 1)
**Agent**: Analyst
**Command**: `/discover:research`

## Purpose
Analyze the competitive landscape, market opportunities, and target user segments for a product idea.

## Input
- User's product idea or problem statement
- `.gemini/context/business-domain.md` (if exists)

## Output
- `_praxis-output/discovery/research-brief.md`

## Steps

### 1. Define the Problem Space
- What problem does this product solve?
- Who experiences this problem?
- How severe/frequent is the problem?

### 2. Identify Target Users
- Define 2-3 primary user segments
- For each segment: demographics, needs, pain points, current solutions
- Identify underserved segments

### 3. Competitive Landscape
- List direct competitors (solve the same problem)
- List indirect competitors (alternative solutions)
- For each competitor:
  - Key features
  - Strengths and weaknesses
  - Pricing model (if known)
  - Market positioning

### 4. Market Gaps
- Features competitors lack
- User segments competitors ignore
- Use cases not well served
- Technology advantages available

### 5. Opportunity Assessment
- Market size estimate (if inferrable)
- Differentiation opportunity
- Key risks and challenges
- Recommended positioning

### 6. Output Format
Write the research brief to `_praxis-output/discovery/research-brief.md` with all sections above. Keep under 150 lines.

### 7. Gate Check
- Problem articulated with target users identified
- Competitive landscape mapped (at least 3 competitors)
- Market gaps identified
- Opportunity assessment included
