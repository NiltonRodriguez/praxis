#!/usr/bin/env python3
"""
PRAXIS Session Restore Hook
Trigger: SessionStart
Purpose: Restore project state from status.yaml, validate context health,
         and report the current project status to the agent.
"""

import re
from datetime import datetime, timezone
from pathlib import Path

_ROOT_MARKER = "GEMINI.md"
_PLACEHOLDER_PATTERN = re.compile(
    r"\{(?:REQUIRED|REQUIRED_IF_FRONTEND"
    r"|PROJECT_NAME|NOMBRE_DEL_PROYECTO"
    r"|CAMPO_REQUERIDO)[^}]*\}"
)


def find_project_root():
    """Walk up from script to find the project root."""
    current = Path(__file__).resolve().parent.parent.parent
    if (current / _ROOT_MARKER).exists():
        return current
    # Fallback: check common locations
    for candidate in [Path.cwd(), Path.cwd().parent]:
        if (candidate / _ROOT_MARKER).exists():
            return candidate
    return Path.cwd()


def load_status(root: Path) -> dict:
    """Load status.yaml if it exists."""
    status_file = root / "_praxis-output" / "status.yaml"
    if not status_file.exists():
        return {}
    try:
        # Use basic YAML parsing without external dependency
        content = status_file.read_text(encoding="utf-8")
        return {"raw": content, "exists": True}
    except Exception as e:
        return {"error": str(e), "exists": False}


def check_context_health(root: Path) -> list:
    """Verify critical context files exist and are non-empty."""
    issues = []
    critical_files = [
        (_ROOT_MARKER, "Root context file"),
        (".gemini/settings.json", "Governance configuration"),
        ("_praxis/governance/golden-rules.md", "Golden rules"),
        ("_praxis/helpers.md", "Shared helper instructions"),
        ("_praxis/config.yaml", "Framework configuration"),
    ]
    for rel_path, description in critical_files:
        full_path = root / rel_path
        if not full_path.exists():
            issues.append(f"MISSING: {rel_path} ({description})")
        elif full_path.stat().st_size == 0:
            issues.append(f"EMPTY: {rel_path} ({description})")
    return issues


def check_output_directories(root: Path) -> dict:
    """Check which output directories have content."""
    phases = {}
    output_dir = root / "_praxis-output"
    if not output_dir.exists():
        return phases

    phase_dirs = {
        "discovery": "Phase 1: Discover",
        "planning": "Phase 2-3: Plan + Validate",
        "architecture": "Phase 4: Architect",
        "design": "Phase 5: Design",
        "stories": "Phase 6: Stories",
        "reviews": "Phase 9: Review",
        "retro": "Phase 10: Retro",
    }
    for dirname, phase_name in phase_dirs.items():
        dir_path = output_dir / dirname
        if dir_path.exists():
            md = list(dir_path.rglob("*.md"))
            yml = list(dir_path.rglob("*.yaml"))
            files = md + yml
            phases[phase_name] = len(files)
        else:
            phases[phase_name] = 0
    return phases


def check_project_configuration(root: Path) -> list:
    """Scan context files for unfilled placeholders.

    Informational only — never blocks.
    """
    warnings = []
    context_files = [
        ".gemini/context/tech-stack.md",
        ".gemini/context/business-domain.md",
        ".gemini/context/project-architecture.md",
        "_praxis-output/project-context.md",
    ]
    for rel_path in context_files:
        full_path = root / rel_path
        if not full_path.exists():
            continue
        try:
            content = full_path.read_text(encoding="utf-8")
            matches = _PLACEHOLDER_PATTERN.findall(content)
            if matches:
                warnings.append(
                    f"{rel_path}: {len(matches)} unfilled placeholder(s)"
                )
        except Exception:
            pass
    return warnings


def _report_context_health(root: Path) -> list[str]:
    """Build report lines for context health check."""
    issues = check_context_health(root)
    if not issues:
        return ["\n✓ Context health: All critical files present"]
    lines = ["\n⚠ Context Health Issues:"]
    lines.extend(f"  - {issue}" for issue in issues)
    return lines


def _report_status_file(root: Path) -> list[str]:
    """Build report lines for status.yaml state."""
    status = load_status(root)
    if status.get("exists"):
        return ["\n✓ Status file: Found (_praxis-output/status.yaml)"]
    if status.get("error"):
        return [f"\n⚠ Status file error: {status['error']}"]
    return ["\n○ Status file: Not found (new project)"]


def _report_phase_progress(root: Path) -> list[str]:
    """Build report lines for phase artifact counts."""
    phases = check_output_directories(root)
    if not phases:
        return []
    lines = ["\nPhase Progress:"]
    for phase, count in phases.items():
        marker = "✓" if count > 0 else "○"
        lines.append(f"  {marker} {phase}: {count} artifact(s)")
    return lines


def _report_configuration(root: Path) -> list[str]:
    """Build report lines for project configuration completeness."""
    warnings = check_project_configuration(root)
    if not warnings:
        return ["\n✓ Project configuration: All context templates filled"]
    lines = ["\n⚠ Project configuration incomplete (run /project:setup):"]
    lines.extend(f"  - {w}" for w in warnings)
    return lines


def main():
    root = find_project_root()
    separator = "=" * 60

    report = [
        separator,
        "PRAXIS Session Restore",
        f"Time: {datetime.now(timezone.utc).isoformat()}",
        f"Root: {root}",
        separator,
    ]

    report.extend(_report_context_health(root))
    report.extend(_report_status_file(root))
    report.extend(_report_phase_progress(root))
    report.extend(_report_configuration(root))

    report.append("\nRun /status for detailed project state and next steps.")
    report.append("Run /help for command reference.")
    report.append(separator)

    print("\n".join(report))


if __name__ == "__main__":
    main()
