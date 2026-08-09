# DORA 2025 AI Capabilities — Alignment Map

> Reference: DORA State of DevOps Report 2025 — AI Capabilities Framework.
>
> This document maps each DORA AI capability to the PRAXIS mechanism that addresses it and
> the file where that mechanism can be read. **It does not score anything.** A self-assigned
> score on a framework the author also wrote is not evidence; the file path is. Where a
> capability is only partially addressed, the limitation is stated in full rather than
> discounted from a number.

---

## Alignment Summary

| # | Capability | PRAXIS mechanism | Where to verify |
|---|-----------|------------------|-----------------|
| 1 | Clear AI Stance | Governance stance document + machine-enforced approval modes and tool allowlists | `core/governance/ai-governance-stance.md`, `.gemini/settings.json` |
| 2 | Small Batches | Artifact chain, batch limits, story scoping caps, commit-per-layer | `core/config.yaml` → `batch_limits`, `core/helpers.md#batch-limits` |
| 3 | Healthy Data | SessionStart context-health check, artifact chain, single status file | `.gemini/scripts/session-restore.py`, `_praxis-output/status.yaml` |
| 4 | User-Centric | INVEST validation, WCAG 2.2 AA in Design, Given-When-Then acceptance criteria | `core/workflows/validate/`, `core/templates/story.md` |
| 5 | AI-Accessible Data | Hierarchical context files with `@import`, JIT directory-scoped context, MCP | `GEMINI.md`, `AGENTS.md`, `backend|frontend|tests/GEMINI.md` |
| 6 | Quality Platforms | 41 commands, 10 gates, hook automation, Builder extension system | `.gemini/commands/`, `core/governance/orchestration-rules.md` |
| 7 | Version Control | Checkpoint-as-gate, conventional commits, version-controlled state, audit log | `.gemini/scripts/gate-checkpoint.py`, `.gemini/scripts/audit-log.py` |

---

## Detailed Alignment

Each entry states the requirement, the mechanism, and — without softening — what the mechanism
does not do.

### 1. Clear AI Stance

**Requirement**: Teams should have a documented, enforceable stance on how AI is used in development.

**PRAXIS mechanism**:
- `ai-governance-stance.md` — approved tools, decision authority, prohibited actions, per-phase human oversight
- `settings.json` — approval modes, tool allowlists, YOLO mode disabled, environment-variable redaction
- Phase-aware approval modes operationalize the stance (Layer 4)
- Golden rules provide behavioural enforcement (Layer 1)

**Limitation**: per-phase approval modes are prompt-based, not enforced by the harness — Gemini
CLI has no per-command `settings.json` switching. An agent that ignores a behavioural
instruction is not stopped by infrastructure. This is stated in `settings.json` under
`_approvalMode_per_phase._doc`.

### 2. Small Batches

**Requirement**: AI-generated changes should be small, reviewable, and incrementally deliverable.

**PRAXIS mechanism**:
- Artifact chain: one artifact in, one artifact out per phase
- Batch limits: 500 generated lines per invocation, split warning at 250
- Story scoping: ≤3 endpoints OR ≤5 UI components per story
- Commit-per-layer convention
- Scale adaptation right-sizes the workload per project level

**Limitation**: the limits are advisory text. The reason code `BATCH_LIMIT_EXCEEDED` exists in
the verdict schema but **nothing computes it** — no script counts generated lines. Until the
deterministic engine ships (`docs/design/deterministic-engine.md`), this capability is a
convention, not a control.

### 3. Healthy Data

**Requirement**: AI agents should work with current, accurate, well-structured data.

**PRAXIS mechanism**:
- SessionStart hook validates context health on every session start
- MCP connections provide live data from GitHub, Jira, Sonar
- Artifact chain ensures agents see fresh predecessor output, not accumulated history
- `_praxis-output/status.yaml` is the single source of truth for project state

**Limitation**: MCP connections require external setup and are unconfigured by default
(`mcpServers` is empty). Gate state in `status.yaml` is only as fresh as the last explicit
invocation of the verdict writer.

### 4. User-Centric

**Requirement**: AI should produce output that serves end users, not just developers.

**PRAXIS mechanism**:
- Phase 3 (Validate) runs INVEST quality gates ensuring requirements are user-testable
- Phase 5 (Design) includes WCAG 2.2 AA accessibility requirements
- PRD template includes success metrics tied to user outcomes
- Definition of Done includes user acceptance criteria
- Story template uses Given-When-Then acceptance criteria

**Limitation**: user research and usability testing are recommended, never automated or gated.
No mechanism verifies that a stated success metric was ever measured.

### 5. AI-Accessible Data

**Requirement**: Project knowledge should be structured for AI consumption.

**PRAXIS mechanism**:
- Hierarchical context files (`GEMINI.md` / `AGENTS.md`) with `@import` modular loading
- Directory-scoped JIT context: `backend/`, `frontend/`, `tests/`
- Knowledge-base router + tiered catalogue — file-based retrieval without retrieval infrastructure
- Artifact chain produces traceable, machine-readable hand-offs between phases

**Limitation**: initial setup requires manually populating four context templates in
`.gemini/context/`; `/project:verify` detects unfilled placeholders but cannot fill them.

### 6. Quality Platforms

**Requirement**: Teams should have platforms that make quality the default, not an afterthought.

**PRAXIS mechanism**:
- 41 commands — every workflow has a defined entry point
- 10 quality gates — every phase has stated criteria
- Hook automation — security scanning, audit logging, checkpointing, drift detection
- Builder system — extensible for team-specific workflows without editing framework core
- Phase-contextual enforcement — approval mode changes with the active phase

**Limitation**: gate criteria are evaluated by the model, not computed from tool output. Two
runs of the same gate on the same artifacts can disagree. Performance and load testing are
defined as workflows but not automated.

### 7. Version Control

**Requirement**: AI-generated work should be fully version-controlled and recoverable.

**PRAXIS mechanism**:
- Checkpoint-as-gate: artifact writes create a checkpoint
- Commit-per-layer convention with conventional commit format
- `_praxis-output/status.yaml` is written by one module, `engine/state.py`, and a project that
  commits its output tree gets a diffable history of every phase and gate verdict
- Audit hooks log tool invocations with timestamps

**Limitation**: checkpointing is a Gemini CLI feature and does not port to other harnesses.
Decoupling it is part of the harness-adapter work in `docs/design/harness-adapters.md`.
