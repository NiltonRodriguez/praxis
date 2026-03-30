#!/usr/bin/env python3
"""
PRAXIS Session Restore Hook
Trigger: SessionStart
Purpose: Restore project state from status.yaml, validate context health,
         and report the current project status to the agent.
"""

from datetime import datetime, timezone
from pathlib import Path

_ROOT_MARKER = "GEMINI.md"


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
        (".gemini/governance/golden-rules.md", "Golden rules"),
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


def main():
    root = find_project_root()
    report = []

    report.append("=" * 60)
    report.append("PRAXIS Session Restore")
    report.append(f"Time: {datetime.now(timezone.utc).isoformat()}")
    report.append(f"Root: {root}")
    report.append("=" * 60)

    # 1. Context health check
    issues = check_context_health(root)
    if issues:
        report.append("\n⚠ Context Health Issues:")
        for issue in issues:
            report.append(f"  - {issue}")
    else:
        report.append("\n✓ Context health: All critical files present")

    # 2. Status file
    status = load_status(root)
    if status.get("exists"):
        report.append("\n✓ Status file: Found (_praxis-output/status.yaml)")
    elif status.get("error"):
        report.append(f"\n⚠ Status file error: {status['error']}")
    else:
        report.append("\n○ Status file: Not found (new project)")

    # 3. Phase progress
    phases = check_output_directories(root)
    if phases:
        report.append("\nPhase Progress:")
        for phase, count in phases.items():
            marker = "✓" if count > 0 else "○"
            report.append(f"  {marker} {phase}: {count} artifact(s)")

    # 4. Recommendation
    report.append("\nRun /status for detailed project state and next steps.")
    report.append("Run /help for command reference.")
    report.append("=" * 60)

    print("\n".join(report))


if __name__ == "__main__":
    main()
