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

### 3. Domain 2: AI/Agentic Security (OWASP LLM + Agentic)

| Check | What to Look For |
|-------|-----------------|
| LLM01: Prompt Injection | Context isolation, input filtering |
| LLM02: Info Disclosure | No secrets in output, redaction enabled |
| LLM06: Excessive Agency | Agent scope restrictions in place |
| AG01: Over-Privileged | Minimum agent permissions |
| AG02: Uncontrolled Exec | Approval modes, YOLO disabled |
| AG04: No Sandboxing | Sandbox config verified |
| AG06: No Logging | Audit hooks active |
| AG08: No Recovery | Checkpointing enabled |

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
