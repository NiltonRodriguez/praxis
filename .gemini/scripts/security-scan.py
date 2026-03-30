#!/usr/bin/env python3
"""
PRAXIS Security Scan Hook
Trigger: AfterTool (write_file)
Purpose: Scan written files for hardcoded secrets, injection patterns,
         and PII before they are committed.
"""

import os
import re
import sys
from pathlib import Path


# Patterns that indicate potential security issues
SECRET_PATTERNS = [
    (
        r'(?i)(api[_-]?key|apikey)\s*[=:]\s*["\']'
        r'[a-zA-Z0-9]{16,}',
        "Potential API key",
    ),
    (
        r'(?i)(secret|password|passwd|pwd)'
        r'\s*[=:]\s*["\'][^"\']{8,}',
        "Potential hardcoded secret",
    ),
    (
        r'(?i)(token)\s*[=:]\s*["\']'
        r'[a-zA-Z0-9._-]{20,}',
        "Potential hardcoded token",
    ),
    (
        r'(?i)(private[_-]?key)\s*[=:]\s*["\']',
        "Potential private key",
    ),
    (
        r'-----BEGIN (?:RSA |EC |DSA )?PRIVATE KEY-----',
        "Private key detected",
    ),
    (
        r'(?i)aws[_-]?secret[_-]?access[_-]?key'
        r'\s*[=:]',
        "AWS secret key reference",
    ),
    (
        r'(?i)database[_-]?url\s*[=:]\s*["\']'
        r'(?:postgres|mysql|mongodb)',
        "Hardcoded database URL",
    ),
]

INJECTION_PATTERNS = [
    (
        r'(?i)\beval\s*\(',
        "eval() usage \u2014 potential code injection",
    ),
    (
        r'(?i)\bexec\s*\(',
        "exec() usage \u2014 potential code injection",
    ),
    (
        r'f["\'].*\{.*\}.*'
        r'(?:SELECT|INSERT|UPDATE|DELETE|DROP)',
        "SQL injection via f-string",
    ),
    (
        r'(?i)(?:cursor|db|conn)\.execute'
        r'\s*\(\s*f["\']',
        "SQL via f-string \u2014 use params",
    ),
    (
        r'(?i)(?:cursor|db|conn)\.execute'
        r'\s*\([^,]*\+',
        "SQL via concat \u2014 use params",
    ),
    (
        r'(?i)innerHTML\s*=',
        "innerHTML \u2014 potential XSS",
    ),
    (
        r'(?i)dangerouslySetInnerHTML',
        "dangerouslySetInnerHTML \u2014 XSS risk",
    ),
    (
        r'(?i)document\.write\s*\(',
        "document.write \u2014 potential XSS",
    ),
]

PII_PATTERNS = [
    (
        r'\b\d{3}-\d{2}-\d{4}\b',
        "Potential SSN pattern",
    ),
    (
        r'\b\d{4}[\s-]?\d{4}[\s-]?\d{4}'
        r'[\s-]?\d{4}\b',
        "Potential credit card number",
    ),
]

# File extensions to scan
SCANNABLE_EXTENSIONS = {
    ".py", ".js", ".ts", ".jsx", ".tsx", ".java", ".go", ".rb",
    ".rs", ".cs", ".php", ".sh", ".bash", ".yaml", ".yml",
    ".json", ".toml", ".env", ".cfg", ".ini", ".conf",
}

# Files to skip
SKIP_PATTERNS = [
    "node_modules", ".git", "__pycache__", ".venv", "dist", "build",
    "security-scan.py",  # Don't scan ourselves
]


def should_scan(filepath: str) -> bool:
    """Determine if a file should be scanned."""
    path = Path(filepath)
    if path.suffix.lower() not in SCANNABLE_EXTENSIONS:
        return False
    for skip in SKIP_PATTERNS:
        if skip in str(path):
            return False
    return True


def scan_file(filepath: str) -> list:
    """Scan a single file for security issues."""
    findings = []
    try:
        content = Path(filepath).read_text(encoding="utf-8", errors="replace")
    except Exception:
        return findings

    lines = content.split("\n")
    all_patterns = (
        [("SECRET", p, d) for p, d in SECRET_PATTERNS]
        + [("INJECTION", p, d) for p, d in INJECTION_PATTERNS]
        + [("PII", p, d) for p, d in PII_PATTERNS]
    )

    for line_num, line in enumerate(lines, 1):
        # Skip comments
        stripped = line.strip()
        is_comment = (
            stripped.startswith("#")
            or stripped.startswith("//")
            or stripped.startswith("*")
        )
        if is_comment:
            continue

        for category, pattern, description in all_patterns:
            if re.search(pattern, line):
                is_high = category in ("SECRET", "PII")
                findings.append({
                    "category": category,
                    "severity": "HIGH" if is_high else "MEDIUM",
                    "file": filepath,
                    "line": line_num,
                    "description": description,
                    "content": stripped[:100],
                })
    return findings


def main():
    """Scan files from arguments or environment."""
    files_to_scan = []

    # Check for files passed as arguments
    if len(sys.argv) > 1:
        files_to_scan = [f for f in sys.argv[1:] if should_scan(f)]

    # Check environment variable (set by Gemini hooks)
    env_file = os.environ.get("GEMINI_TOOL_OUTPUT_FILE", "")
    if env_file and should_scan(env_file):
        files_to_scan.append(env_file)

    if not files_to_scan:
        return

    all_findings = []
    for filepath in files_to_scan:
        all_findings.extend(scan_file(filepath))

    if all_findings:
        print(f"\n⚠ PRAXIS Security Scan: {len(all_findings)} finding(s)")
        for f in all_findings:
            print(f"  [{f['severity']}] {f['description']}")
            print(f"    File: {f['file']}:{f['line']}")
            print(f"    Content: {f['content']}")
            print()

        high_count = sum(
            1 for f in all_findings
            if f["severity"] == "HIGH"
        )
        if high_count > 0:
            print(
                f"⛔ {high_count} HIGH severity"
                " finding(s) — review before committing"
            )
    else:
        print("✓ PRAXIS Security Scan: No issues found")


if __name__ == "__main__":
    main()
