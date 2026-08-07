# Workflow: PRFAQ (Press Release / Frequently Asked Questions)

**Phase**: Plan (Phase 2)
**Agent**: Product Manager
**Command**: `/plan:prfaq`

## Purpose
Create an Amazon Working Backwards document — a press release written from the customer's perspective, supplemented with FAQs — to sharpen product vision before detailed requirements.

## Input
- `_praxis-output/discovery/research-brief.md` (if exists)
- User's product vision

## Output
- `_praxis-output/planning/PRFAQ.md`

## Steps

### 1. Write the Press Release
Write as if the product has launched. Include:
- **Headline**: Customer-focused benefit (not feature)
- **Subheadline**: Who the customer is and how they benefit
- **Problem paragraph**: Describe the pain point from the customer's perspective
- **Solution paragraph**: How the product solves the problem
- **Quote from company leader**: Why the company built this
- **How it works**: 3-4 step explanation of the customer experience
- **Quote from customer**: Testimonial from a hypothetical early user
- **Call to action**: How to get started

### 2. External FAQ (Customer Questions)
5-10 questions a customer would ask:
- What does it cost?
- How is it different from {competitor}?
- What do I need to get started?
- How does my data stay safe?
- What if I need help?

### 3. Internal FAQ (Stakeholder Questions)
5-10 questions from engineering, sales, or leadership:
- What are the biggest technical risks?
- How long will development take?
- What's the expected adoption timeline?
- How does this fit with our existing products?
- What are the success metrics?

### 4. Recommendation
- Recommend using PRFAQ alongside the PRD (not as replacement)
- PRFAQ sharpens vision; PRD defines implementation requirements
- Recommend: `/plan:prd` to create detailed requirements from this vision
