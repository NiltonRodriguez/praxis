# Workflow: Product Brief

**Phase**: Plan (Phase 2)
**Agent**: Product Manager
**Command**: `/plan:brief`

## Purpose
Create a lightweight product brief for Level 0-1 projects — enough to guide a small implementation without full requirements engineering.

## Input
- `_praxis-output/discovery/research-brief.md` (if exists)
- User's feature description or requirement

## Output
- `_praxis-output/planning/product-brief.md`

## Steps

### 1. Read Context
- Read discovery output (if exists) or user's input
- Identify the core problem and proposed solution

### 2. Write Product Brief
Use template: @_praxis/templates/product-brief.md

Include:
- **Problem Statement**: What problem this solves (2-3 sentences)
- **Proposed Solution**: What we're building (2-3 sentences)
- **Target Users**: Who benefits from this
- **Key Features**: Bulleted list of capabilities (3-8 items)
- **Success Criteria**: How we know it's working (measurable)
- **Out of Scope**: What we're explicitly NOT building
- **Technical Considerations**: Known constraints or dependencies

Keep the entire document under 100 lines.

### 3. Gate 2 Mini-Check
- Problem statement is clear: YES/NO
- Solution is specific: YES/NO
- Key features listed with success criteria: YES/NO

### 4. Recommend Next Step
- Level 0: Proceed directly to `/build:quick`
- Level 1: Proceed to `/build:story` (create story from brief)
