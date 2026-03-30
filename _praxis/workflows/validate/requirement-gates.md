# Workflow: Requirement Quality Gates

**Phase**: Validate (Phase 3)
**Agent**: Validator
**Command**: `/validate:requirements`

## Purpose
Run a 5-step validation pipeline on requirements to ensure they are atomic, INVEST-compliant, complete, conflict-free, and ready for architecture and implementation.

## Input
- `_praxis-output/planning/PRD.md` or `product-brief.md`
- `.gemini/governance/definition-of-ready.md`

## Output
- Annotated PRD with validation results (inline or appended)

## Steps

### Step 0: Granularity Check
For each requirement:
1. Scan for compound statements ("and", "or" connecting distinct behaviors)
2. Check if the requirement describes more than one testable behavior
3. Flag requirements needing splitting

**Pass criteria**: No compound requirements found
**Remediation**: Split each compound requirement into atomic statements

### Step 1: INVEST + IEEE 830 Compliance
For each requirement, evaluate:

| Criterion | Question |
|-----------|----------|
| Independent | Can this be implemented without other incomplete requirements? |
| Negotiable | Does it state "what" rather than "how"? |
| Valuable | Does it deliver user or stakeholder value? |
| Estimable | Is there enough detail to estimate effort? |
| Small | Can it be completed in one sprint? |
| Testable | Does it have verifiable acceptance criteria? |
| Unambiguous | Is there only one possible interpretation? |
| Complete | Is all necessary information present? |
| Consistent | Does it avoid contradicting other requirements? |

**Pass criteria**: All requirements pass all 9 criteria
**Remediation**: For each failure, provide specific rewrite suggestion

### Step 2: Completeness Assessment
1. List all entities referenced across requirements
2. Verify each entity is defined (not just mentioned)
3. For each flow, check:
   - Happy path fully described
   - Error/exception paths defined
   - Edge cases identified
4. For each NFR, verify measurable target exists (not "should be fast")
5. List external dependencies

**Pass criteria**: No missing definitions, paths, or measurable targets
**Remediation**: List gaps with suggested additions

### Step 2.1: Conflict Resolution
1. Cross-reference all requirements pairwise
2. Look for:
   - Direct contradictions (A says X, B says not-X)
   - Priority conflicts (both A and B are "Must" but resource-conflicting)
   - Ambiguous boundaries (A and B overlap in scope)
3. Flag conflicts with both requirement IDs

**Pass criteria**: No unresolved contradictions
**Remediation**: For each conflict, recommend resolution with rationale

### Step 3: What / Where / Why Coverage
For each requirement, verify it answers:
- **What**: What behavior or capability does this deliver?
- **Where**: Which component, layer, or module owns this?
- **Why**: What business need or user value justifies this?

**Pass criteria**: All three dimensions covered for every requirement
**Remediation**: Annotate requirements with missing dimensions

### Final Report

```markdown
## Validation Results — {date}

| Step | Gate | Result | Findings |
|------|------|--------|----------|
| 0 | Granularity | PASS/FAIL | {N} compound requirements |
| 1 | INVEST + IEEE 830 | PASS/FAIL | {N} non-compliant |
| 2 | Completeness | PASS/FAIL | {N} gaps |
| 2.1 | Conflict Resolution | PASS/FAIL | {N} conflicts |
| 3 | What/Where/Why | PASS/FAIL | {N} incomplete |

**Overall: PASS / FAIL**

{If FAIL: detailed list of issues with remediation}
{If PASS: "Recommend proceeding to /architect:design"}
```
