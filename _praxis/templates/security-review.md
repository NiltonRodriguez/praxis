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

## Domain 2: AI Security (OWASP LLM Top 10:2025 + Agentic Top 10:2026)

> Mark risks as N/A if the project does not use AI/LLM features.
> Agentic risks (ASI-*) apply to agentic/autonomous AI capabilities.

### OWASP LLM Top 10:2025

| # | Risk | Status | Findings |
|---|------|--------|----------|
| LLM01 | Prompt Injection | {PASS/FINDING/N/A} | {Details or "No issues found"} |
| LLM02 | Sensitive Info Disclosure | {PASS/FINDING/N/A} | {Details} |
| LLM03 | Supply Chain | {PASS/FINDING/N/A} | {Details} |
| LLM04 | Data and Model Poisoning | {PASS/FINDING/N/A} | {Details} |
| LLM05 | Improper Output Handling | {PASS/FINDING/N/A} | {Details} |
| LLM06 | Excessive Agency | {PASS/FINDING/N/A} | {Details} |
| LLM07 | System Prompt Leakage | {PASS/FINDING/N/A} | {Details} |
| LLM08 | Vector and Embedding Weaknesses | {PASS/FINDING/N/A} | {Details} |
| LLM09 | Misinformation | {PASS/FINDING/N/A} | {Details} |
| LLM10 | Unbounded Consumption | {PASS/FINDING/N/A} | {Details} |

### OWASP Top 10 for Agentic Applications 2026

> Mark as N/A if the project has no agentic/autonomous AI capabilities.

| # | Risk | Status | Findings |
|---|------|--------|----------|
| ASI01 | Agent Goal Hijack | {PASS/FINDING/N/A} | {Details or "No issues found"} |
| ASI02 | Tool Misuse | {PASS/FINDING/N/A} | {Details} |
| ASI03 | Identity & Privilege Abuse | {PASS/FINDING/N/A} | {Details} |
| ASI04 | Agentic Supply Chain Vulnerabilities | {PASS/FINDING/N/A} | {Details} |
| ASI05 | Unexpected Code Execution | {PASS/FINDING/N/A} | {Details} |
| ASI06 | Memory & Context Poisoning | {PASS/FINDING/N/A} | {Details} |
| ASI07 | Insecure Inter-Agent Communication | {PASS/FINDING/N/A} | {Details} |
| ASI08 | Cascading Failures | {PASS/FINDING/N/A} | {Details} |
| ASI09 | Human-Agent Trust Exploitation | {PASS/FINDING/N/A} | {Details} |
| ASI10 | Rogue Agents | {PASS/FINDING/N/A} | {Details} |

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
