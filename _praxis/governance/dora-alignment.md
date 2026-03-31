# DORA 2025 AI Capabilities — Alignment Checklist

> Reference: DORA State of DevOps Report 2025 — AI Capabilities Framework

---

## Alignment Summary

| # | Capability | Score | Status |
|---|-----------|-------|--------|
| 1 | Clear AI Stance | 9/10 | Implemented |
| 2 | Small Batches | 9/10 | Implemented |
| 3 | Healthy Data | 9/10 | Implemented |
| 4 | User-Centric | 9/10 | Implemented |
| 5 | AI-Accessible Data | 9/10 | Implemented |
| 6 | Quality Platforms | 9/10 | Implemented |
| 7 | Version Control | 9/10 | Implemented |
| **Weighted Average** | | **9.0/10** | |

---

## Detailed Alignment

### 1. Clear AI Stance (9/10)

**Requirement**: Teams should have a documented, enforceable stance on how AI is used in development.

**PRAXIS Implementation**:
- `ai-governance-stance.md` — mandatory governance document with approved tools, decision authority, prohibited actions
- `settings.json` — machine-enforces the stance via approval modes, tool allowlists, YOLO disabled
- Phase-aware approval modes operationalize the stance (Layer 4)
- Golden rules provide behavioral enforcement (Layer 1)

**Gap**: Score limited to 9/10 because Gemini CLI cannot fully prevent an agent from ignoring behavioral instructions.

### 2. Small Batches (9/10)

**Requirement**: AI-generated changes should be small, reviewable, and incrementally deliverable.

**PRAXIS Implementation**:
- Artifact chain: one artifact in, one artifact out per phase
- Batch limits in GEMINI.md: max 500 lines per invocation, flag at 250
- Story scoping: ≤3 endpoints OR ≤5 components per story
- Commit-per-layer convention
- Scale adaptation right-sizes workload per project level

**Gap**: Enforcement of line limits is advisory (Layer 1), not programmatic.

### 3. Healthy Data (9/10)

**Requirement**: AI agents should work with current, accurate, well-structured data.

**PRAXIS Implementation**:
- SessionStart hook validates context health on every session start
- MCP connections provide live data from GitHub, Jira, Sonar
- Artifact chain ensures agents see fresh predecessor data, not stale history
- `_praxis-output/status.yaml` is the single source of truth for project state
- JIT context auto-discovery loads rules when the agent touches relevant directories

**Gap**: MCP connections require external setup and may not be available in all environments.

### 4. User-Centric (9/10)

**Requirement**: AI should produce output that serves end users, not just developers.

**PRAXIS Implementation**:
- Phase 3 (Validate) runs INVEST quality gates ensuring requirements are user-testable
- Phase 5 (Design) includes WCAG 2.2 AA accessibility requirements
- PRD template includes success metrics tied to user outcomes
- Definition of Done includes user acceptance criteria
- Story template includes acceptance criteria in Given-When-Then format

**Gap**: User research and usability testing are recommended but not automated.

### 5. AI-Accessible Data (9/10)

**Requirement**: Project knowledge should be structured for AI consumption.

**PRAXIS Implementation**:
- GEMINI.md hierarchy is Gemini-native context engineering
- `@import` enables modular loading without duplication
- JIT context: `backend/GEMINI.md`, `frontend/GEMINI.md`, `tests/GEMINI.md` auto-discovered
- MCP integration provides external structured data
- Artifact chain ensures traceable, machine-readable handoffs between phases

**Gap**: Initial setup requires manual population of context templates.

### 6. Quality Platforms (9/10)

**Requirement**: Teams should have platforms that make quality the default, not an afterthought.

**PRAXIS Implementation**:
- PRAXIS itself IS the quality platform
- 30 custom commands — every workflow has a defined entry point
- 10 quality gates — every phase has measurable criteria
- Hook automation — security scanning, audit logging, state management
- Builder system — extensible for team-specific quality workflows
- Phase-contextual enforcement — approval modes change with development phase

**Gap**: Performance testing and load testing are planned but not automated by hooks.

### 7. Version Control (9/10)

**Requirement**: AI-generated work should be fully version-controlled and recoverable.

**PRAXIS Implementation**:
- Checkpoint-as-gate: every phase gate creates a Gemini checkpoint
- Commit-per-layer convention with conventional commit format
- `_praxis-output/status.yaml` is version-controlled
- Audit hooks log every tool invocation with timestamps
- SessionStart hook restores state from `status.yaml` + checkpoint history

**Gap**: Checkpoint management is tied to Gemini CLI; not portable to other AI tools.
