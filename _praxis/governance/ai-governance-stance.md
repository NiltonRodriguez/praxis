# AI Governance Stance

> DORA 2025 Capability 1: Teams should have a clear, documented stance on AI usage.

---

## AI Usage Policy

This project uses AI agents governed by the PRAXIS framework. Quality and security controls are applied per phase: mandatory human approval gates, a four-domain security review, and a full regression suite before every change.

### Approved AI Tools

| Tool | Usage | Governance Level |
|------|-------|-----------------|
| Gemini CLI | Full workflow execution (commands, hooks, sandboxing) | Full PRAXIS enforcement (4 layers) |
| Antigravity IDE | IDE-native agentic development (rules, workflows, skills) | Full PRAXIS enforcement (4 layers) |
| Google Code Assist | Inline completion, quick chat, code suggestions | Layers 1-3 (no phase context) |
| Jules | Async story implementation, scheduled maintenance | Layer 1 (behavioral — AGENTS.md) + Scheduled Tasks |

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

### Human Oversight Requirements

- **Planning phases** (Discover, Plan, Validate): All outputs require human review (`approve_always`)
- **Architecture & Design phases**: All decisions require human approval (`approve_always`)
- **Build phase**: Auto-approved within batch limits, but code review required before merge
- **Review phase**: Final human gate — security and accessibility must be human-validated
- **Retro phase**: Human reviews retrospective insights and approves action items

### Bias & Fairness Considerations

- PRD template includes a fairness and bias section
- Architecture decisions must document impact on different user groups
- Test strategy must include edge cases for diverse user populations
- Accessibility review (WCAG 2.2 AA) is mandatory for all UI changes

### Transparency & Accountability

- Every AI action is logged in `_praxis-output/audit/session-{date}.yaml`
- Every generated artifact includes creation timestamp and responsible agent
- `_praxis-output/status.yaml` provides full project state visibility
- Checkpoint-as-gate protocol enables rollback of any AI-generated work
