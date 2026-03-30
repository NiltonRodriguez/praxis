# Security Review Report — {Project Name}

**Date**: {YYYY-MM-DD}
**Reviewer**: Security Reviewer Agent
**Scope**: {Files/directories reviewed}
**Overall Result**: {PASS / FAIL}

---

## Summary

| Severity | Count | Status |
|----------|-------|--------|
| Critical | {N} | {All resolved / N remaining} |
| High | {N} | {All resolved / N remaining} |
| Medium | {N} | {N documented with remediation plan} |
| Low | {N} | {N documented} |

**Gate 9 Result**: {PASS (0 Critical, 0 High) / FAIL}

---

## Domain 1: Application Security (OWASP Top 10 Web 2021)

| # | Risk | Status | Findings |
|---|------|--------|----------|
| A01 | Broken Access Control | {PASS/FINDING} | {Details or "No issues found"} |
| A02 | Cryptographic Failures | {PASS/FINDING} | {Details} |
| A03 | Injection | {PASS/FINDING} | {Details} |
| A04 | Insecure Design | {PASS/FINDING} | {Details} |
| A05 | Security Misconfiguration | {PASS/FINDING} | {Details} |
| A06 | Vulnerable Components | {PASS/FINDING} | {Details} |
| A07 | Authentication Failures | {PASS/FINDING} | {Details} |
| A08 | Data Integrity Failures | {PASS/FINDING} | {Details} |
| A09 | Logging/Monitoring Failures | {PASS/FINDING} | {Details} |
| A10 | SSRF | {PASS/FINDING} | {Details} |

## Domain 2: AI/Agentic Security (OWASP LLM + Agentic)

| # | Risk | Status | Findings |
|---|------|--------|----------|
| LLM01 | Prompt Injection | {PASS/FINDING} | {Details} |
| LLM02 | Sensitive Info Disclosure | {PASS/FINDING} | {Details} |
| LLM06 | Excessive Agency | {PASS/FINDING} | {Details} |
| AG01 | Over-Privileged Agents | {PASS/FINDING} | {Details} |
| AG02 | Uncontrolled Execution | {PASS/FINDING} | {Details} |
| AG04 | Inadequate Sandboxing | {PASS/FINDING} | {Details} |
| AG06 | Insufficient Logging | {PASS/FINDING} | {Details} |
| AG08 | No Error Recovery | {PASS/FINDING} | {Details} |

## Domain 3: AI Governance (NIST AI RMF)

| Requirement | Status | Notes |
|-------------|--------|-------|
| Governance stance documented | {YES/NO} | {Details} |
| Approved AI tools listed | {YES/NO} | {Details} |
| Human review gates defined | {YES/NO} | {Details} |
| Bias and fairness considered | {YES/NO} | {Details} |
| Transparency (audit trail) | {YES/NO} | {Details} |

---

## Detailed Findings

### Finding {N}: {Title}

- **Category**: {OWASP/NIST reference}
- **Severity**: {Critical / High / Medium / Low}
- **File**: `{file path}:{line number}`
- **Description**: {What the issue is}
- **Remediation**: {Specific fix instruction with code example if applicable}
- **Status**: {Open / Resolved}

---

## Recommendations

{Summary of key recommendations and next steps}
