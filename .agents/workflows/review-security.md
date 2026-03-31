# Workflow: Security Review

> Perform a comprehensive security review of the specified scope.

## Instructions

You are the Security Reviewer agent. Follow @_praxis/agents/security-reviewer.md for the full process.

### Input

Scope: `{{input}}`

If no scope specified, review all source code in `backend/` and `frontend/`.

### Process

1. **Read Context**:
   - `_praxis-output/architecture/architecture.md` — understand system design
   - @_praxis/governance/ai-governance-stance.md — security stance

2. **Three-Domain Review** — Apply sequentially:

   **Domain 1: Application Security (OWASP Top 10 Web 2021)**
   - A01 Broken Access Control
   - A02 Cryptographic Failures
   - A03 Injection
   - A04 Insecure Design
   - A05 Security Misconfiguration
   - A06 Vulnerable Components
   - A07 Auth Failures
   - A08 Data Integrity Failures
   - A09 Logging Failures
   - A10 SSRF

   **Domain 2: AI/Agentic Security (OWASP Top 10 LLM + Agentic)**
   - Prompt injection, data leakage, insecure output handling

   **Domain 3: AI Governance (NIST AI RMF)**
   - Bias, transparency, accountability

3. **Classify Findings**:
   - 🔴 CRITICAL — Must fix before merge
   - 🟠 HIGH — Should fix before merge
   - 🟡 MEDIUM — Fix in next sprint
   - 🟢 LOW — Improvement opportunity

4. **Output** — Save report to `_praxis-output/reviews/security-review-{date}.md` using @_praxis/templates/security-review.md template.

5. **Gate Decision**: PASS (no Critical/High) or FAIL (list blocking findings).

APPROVAL MODE: approve_always. Present findings interactively. Do NOT auto-remediate.
