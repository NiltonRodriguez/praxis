# PRAXIS Governance Rules

> Activation: Always On
> AI governance stance and phase-based approval guidance.

## AI Governance Stance

This project uses AI agents governed by the PRAXIS framework. Quality and security controls are applied per phase: mandatory human approval gates, a four-domain security review, and a full regression suite before every change.

### AI Decision Authority

| Decision Type | Authority | Approval Required |
|---------------|-----------|-------------------|
| Architecture decisions | Human (with AI recommendation) | Always |
| Security-sensitive changes | Human (with AI recommendation) | Always |
| Code generation (bounded) | AI within batch limits | Phase-dependent |
| Test generation | AI within test scope | Auto-approved |
| Documentation generation | AI from templates | Phase-dependent |

### Prohibited AI Actions

- Autonomous deployment to production
- Modification of security controls or governance files
- Generation of code exceeding batch limits without user approval
- Access to production data or credentials
- Bypassing quality gates or approval modes

### Human Oversight by Phase

| Phase | Review Policy | Rationale |
|-------|--------------|-----------|
| Discover / Plan | Request Review | Critical decisions — human reviews everything |
| Validate | Request Review | Quality gate — assessment only |
| Architect / Design | Request Review | Foundational decisions need human approval |
| Stories | Always Proceed | Formulaic generation — safe to auto-approve |
| Build | Always Proceed | Fast iteration bounded by batch limits |
| Test | Always Proceed | Test generation is safe |
| Review | Request Review | Final human gate before merge |
| Retro | Request Review | Retrospective insights need human validation |

> In Antigravity Agent Settings, set Review Policy to match the phase you're working in.

## Quality Standards

| Standard | File | Required By |
|----------|------|-------------|
| Definition of Done (L2+) | @_praxis/governance/definition-of-done.md | Review phase |
| Definition of Ready (L2+) | @_praxis/governance/definition-of-ready.md | Validate phase |
| DoR Level 0-1 | @_praxis/governance/definition-of-ready-L0-L1.md | `/build-quick`, `/build-spec` |
| DoD Level 0-1 | @_praxis/governance/definition-of-done-L0-L1.md | `/build-quick`, `/build-spec` |
| DORA 2025 Alignment | @_praxis/governance/dora-alignment.md | All phases |

## Scale Adaptation

Not every task needs all 10 phases. Use the Antigravity `/task-classify` workflow to determine the right level:

| Level | Scope | Entry Workflow |
|-------|-------|----------------|
| **0** Micro | 1 file, bug fix | `/build-quick` |
| **1** Small | ≤3 files, single feature | `/build-spec` |
| **2** Medium | ≤10 files, feature set | `/plan-brief` |
| **3** Large | ≤40 files, system increment | `/discover-brainstorm` |
| **4** Enterprise | >40 files, full product | Full pipeline |

## Security Requirements

All code must comply with:
- OWASP Top 10 Web 2021 (application security)
- OWASP Top 10 LLM + Agentic (AI/agentic security)
- NIST AI RMF 100-1 / 600-1 (AI governance)

See @_praxis/governance/ai-governance-stance.md for the full governance policy.
