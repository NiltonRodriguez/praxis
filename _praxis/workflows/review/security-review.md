# Workflow: Security Review

**Phase**: Review (Phase 9)
**Agent**: Security Reviewer
**Command**: `/review:security {scope}`

## Purpose
Conduct a 3-domain security review covering OWASP Web, OWASP LLM/Agentic, and NIST AI governance — producing a findings report with severity classifications and remediation instructions.

## Input
- Source code (specified scope or all modified files)
- Test files
- `_praxis-output/architecture/architecture.md`
- `_praxis/governance/ai-governance-stance.md`

## Output
- `_praxis-output/reviews/security-review-{YYYY-MM-DD}.md`

## Steps

### 1. Determine Scope
- If `{scope}` specified: review those files/directories
- If no scope: review all source code modified since last review

### 2. Domain 1: Application Security (OWASP Top 10 Web 2021)

| Check | What to Look For |
|-------|-----------------|
| A01: Access Control | Auth on all endpoints, RBAC correctly applied |
| A02: Crypto Failures | No plaintext secrets, proper hashing algorithms |
| A03: Injection | Parameterized queries, no eval/exec, input sanitization |
| A04: Insecure Design | Threat model exists, defense in depth |
| A05: Misconfiguration | CORS, security headers, debug disabled |
| A06: Vulnerable Components | Known CVEs in dependencies |
| A07: Auth Failures | Brute force protection, session management |
| A08: Data Integrity | Unsigned data, unsafe deserialization |
| A09: Logging Failures | Security events logged, no PII in logs |
| A10: SSRF | User-controlled URLs validated |

### 3. Domain 2: AI Security (OWASP LLM Top 10:2025 + Agentic Top 10:2026)

> If the project does not use AI/LLM features, mark LLM checks as N/A.
> Agentic checks (ASI-*) apply to agentic/autonomous AI capabilities.

#### OWASP LLM Top 10:2025

| Check | What to Look For |
|-------|-----------------|
| LLM01: Prompt Injection | Context isolation, input filtering, system/user prompt separation |
| LLM02: Info Disclosure | No secrets in output, redaction enabled, PII filtering |
| LLM03: Supply Chain | Model provenance verified, plugins/extensions from trusted sources, dependency scanning for AI libs |
| LLM04: Data & Model Poisoning | Training/fine-tuning data validated, embedding sources verified, data integrity checks |
| LLM05: Improper Output Handling | LLM outputs validated/sanitized before rendering in UI or passing to downstream functions; no raw LLM output in SQL, shell commands, or HTML; treat LLM output as untrusted |
| LLM06: Excessive Agency | Agent scope restrictions in place, tool allowlists, human-in-the-loop for destructive actions |
| LLM07: System Prompt Leakage | System prompts not exposed via API responses, error messages, or client-side code; prompt content not logged in user-accessible logs |
| LLM08: Vector & Embedding Weaknesses | Access controls on vector stores, embedding injection protections, query filtering |
| LLM09: Misinformation | Output grounding with retrieval/citations, confidence indicators, factual validation for critical outputs, disclaimers for AI-generated content |
| LLM10: Unbounded Consumption | Rate limiting on LLM API calls, token/cost budgets per request, timeout limits, queue depth caps, abuse prevention for repeated large prompts |

#### OWASP Top 10 for Agentic Applications 2026

> If the project has no agentic/autonomous AI, mark as N/A.

| Check | What to Look For |
|-------|------------------|
| ASI01: Agent Goal Hijack | System prompt integrity, context isolation, injection-resistant prompt design |
| ASI02: Tool Misuse | Tool allowlists enforced, tool inputs validated, destructive tool calls require approval |
| ASI03: Identity & Privilege Abuse | Least-privilege per agent, credential isolation, no credential sharing between agents |
| ASI04: Agentic Supply Chain | Plugins/MCP servers from trusted sources, tool definitions integrity-checked, dependency scanning for AI libs |
| ASI05: Unexpected Code Execution | Code execution sandboxed, no user-controlled eval/exec paths, generated code reviewed before running |
| ASI06: Memory & Context Poisoning | Persistent memory validated, context window sanitized, embedding stores access-controlled |
| ASI07: Insecure Inter-Agent Communication | Agent-to-agent messages authenticated, message integrity verified, no trust by default |
| ASI08: Cascading Failures | Circuit breakers on agent chains, failure isolation, blast radius limits |
| ASI09: Human-Agent Trust Exploitation | Critical actions require explicit human approval, agent explanations verified, confidence indicators provided |
| ASI10: Rogue Agents | Agent behavior monitoring, kill-switch available, anomaly detection on actions |

### 4. Domain 3: AI Governance (NIST AI RMF)

| Check | What to Look For |
|-------|-----------------|
| Governance stance | Document exists and is current |
| Approved tools | Listed and enforced via settings.json |
| Human oversight | Phase-appropriate approval modes |
| Bias awareness | Considered in requirements and design |
| Transparency | Audit trail enabled |

### 5. Produce Report
Use template: @_praxis/templates/security-review.md

For each finding:
- **Category**: OWASP/NIST reference
- **Severity**: Critical / High / Medium / Low
- **File:Line**: Location (if applicable)
- **Description**: What the issue is
- **Remediation**: Specific fix instruction

### 6. Gate 9 Check
- Critical findings: must be 0
- High findings: must be 0
- Medium: documented with remediation plan
- Low: documented (acceptable)
