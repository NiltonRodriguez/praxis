# Workflow: Readiness Check

**Phase**: Architect (Phase 4)
**Agent**: Architect
**Command**: `/architect:readiness`

## Purpose
Evaluate architecture completeness against validated requirements and produce a readiness score. The architecture must score ≥90% to pass Gate 4.

## Input
- `_praxis-output/architecture/architecture.md`
- `_praxis-output/planning/PRD.md` (validated)

## Output
- Readiness score (0-100%) with dimension breakdown
- Gate 4 result: PASS or FAIL

## Steps

### 1. Read Architecture and PRD
Load both documents to cross-reference.

### 2. Evaluate Dimensions

#### Component Coverage (20%)
- List all features from PRD
- For each feature, verify a component is assigned as owner
- Score: (features with component) / (total features) × 100

#### Data Model Completeness (20%)
- List all entities referenced in PRD
- For each entity, verify: defined with fields, types, relationships
- Score: (fully defined entities) / (total referenced entities) × 100

#### API Coverage (20%)
- List all operations implied by PRD requirements
- For each operation, verify: endpoint defined with method, path, schemas
- Score: (defined endpoints) / (required operations) × 100

#### NFR Strategies (15%)
- List all NFRs from PRD
- For each NFR, verify: strategy defined with measurable target
- Score: (addressed NFRs) / (total NFRs) × 100

#### Integration Points (10%)
- List all external systems referenced in PRD
- For each, verify: integration method documented
- Score: (documented integrations) / (referenced systems) × 100

#### Security Model (10%)
- Authentication method defined: YES (100) / NO (0)
- Authorization model defined: YES (100) / NO (0)
- Score: average

#### Observability (5%)
- Logging strategy defined: YES (100) / NO (0)
- Monitoring approach defined: YES (100) / NO (0)
- Error tracking defined: YES (100) / NO (0)
- Score: average

#### Resource Efficiency (Advisory — not weighted into gate score)
- Caching strategy documented for read-heavy paths: YES / NO
- Async processing strategy for non-blocking work: YES / NO
- Data pagination strategy for list endpoints: YES / NO
- Infrastructure right-sizing rationale: YES / NO
- Score: average (reported separately; does not affect the 90% gate)

> **Enforcement by project maturity** (see `config.yaml → green_enforcement`):
> - `enforce` (greenfield / early / not-mature): Resource Efficiency score below 50% = **FAIL** (blocking — architecture must address efficiency before proceeding)
> - `advise` (mature / brownfield): Resource Efficiency score below 50% = **WARNING** (advisory — reported but does not block Gate 4)

### 3. Calculate Weighted Score
```
Total = (Component × 0.20) + (DataModel × 0.20) + (API × 0.20) +
        (NFR × 0.15) + (Integration × 0.10) + (Security × 0.10) +
        (Observability × 0.05)
```

### 4. Gate 4 Decision

**Score ≥ 90%**: PASS
- Create checkpoint: `praxis-gate-4-architecture`
- Recommend: `/design:ux` (Level 3+) or `/stories:breakdown` (Level 2)

**Score < 90%**: FAIL
- List gaps ordered by weight (highest impact first)
- For each gap: what's missing and suggested addition
- Recommend: re-running `/architect:design` after addressing gaps
