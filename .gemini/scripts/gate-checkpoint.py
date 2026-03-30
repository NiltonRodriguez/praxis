#!/usr/bin/env python3
"""
PRAXIS Gate Checkpoint Hook
Trigger: AfterTool (manual invocation or integrated into gate checks)
Purpose: Create a Gemini checkpoint when a quality gate passes,
         and update status.yaml with the gate result.
"""

import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

_ROOT_MARKER = "GEMINI.md"


def find_project_root():
    """Walk up from script location to find the project root."""
    current = Path(__file__).resolve().parent.parent.parent
    if (current / _ROOT_MARKER).exists():
        return current
    return Path.cwd()


def update_status(root: Path, phase: str, status: str, checkpoint: str = ""):
    """Update the phase status in status.yaml."""
    status_file = root / "_praxis-output" / "status.yaml"
    timestamp = datetime.now(timezone.utc).isoformat()

    if not status_file.exists():
        # Create initial status file
        content = f"""# PRAXIS Project State
# Updated by gate-checkpoint.py

project:
  name: "{{Project Name}}"
  level: auto
  started: "{datetime.now(timezone.utc).strftime('%Y-%m-%d')}"
  last_session: "{timestamp}"

phases:
  {phase}:
    status: {status}
    updated_at: "{timestamp}"
"""
        if checkpoint:
            content += f'    checkpoint: "{checkpoint}"\n'
        status_file.write_text(content, encoding="utf-8")
        return

    # Append or update phase entry
    existing = status_file.read_text(encoding="utf-8")

    # Update last_session timestamp
    existing = re.sub(
        r'last_session:.*',
        f'last_session: "{timestamp}"',
        existing
    )

    # Check if phase already exists in the file
    phase_pattern = rf'  {phase}:\n'
    if re.search(phase_pattern, existing):
        # Update existing phase
        phase_block = (
            rf'(  {phase}:\n(?:    \w+:.*\n)*)'
        )
        replacement = (
            f'  {phase}:\n'
            f'    status: {status}\n'
            f'    updated_at: "{timestamp}"\n'
        )
        if checkpoint:
            replacement += (
                f'    checkpoint: "{checkpoint}"\n'
            )
        existing = re.sub(
            phase_block, replacement, existing
        )
    else:
        # Append new phase
        new_entry = (
            f'\n  {phase}:\n'
            f'    status: {status}\n'
            f'    updated_at: "{timestamp}"\n'
        )
        if checkpoint:
            new_entry += (
                f'    checkpoint: "{checkpoint}"\n'
            )
        existing += new_entry

    status_file.write_text(existing, encoding="utf-8")


def create_checkpoint(name: str):
    """Attempt to create a Gemini checkpoint."""
    try:
        result = subprocess.run(
            ["gemini", "checkpoint", name],
            capture_output=True,
            text=True,
            timeout=30,
        )
        if result.returncode == 0:
            print(f"✓ Checkpoint created: {name}")
        else:
            msg = (
                "○ Checkpoint not available"
                f" (Gemini CLI feature): {name}"
            )
            print(msg)
    except FileNotFoundError:
        msg = f"Gemini CLI not found — recorded: {name}"
        print(f"○ {msg}")
    except subprocess.TimeoutExpired:
        msg = f"Checkpoint timed out — recorded: {name}"
        print(f"○ {msg}")
    except Exception as e:
        print(f"○ Checkpoint error: {e} — name recorded: {name}")


def main():
    """Main entry point.

    Usage: python gate-checkpoint.py <phase> <pass|fail> [checkpoint-name]

    Examples:
      python gate-checkpoint.py discover pass praxis-gate-1-discovery
      python gate-checkpoint.py validate fail
    """
    if len(sys.argv) < 3:
        print(
            "Usage: python gate-checkpoint.py"
            " <phase> <pass|fail> [checkpoint-name]"
        )
        sys.exit(1)

    phase = sys.argv[1]
    result = sys.argv[2].lower()
    checkpoint_name = sys.argv[3] if len(sys.argv) > 3 else ""

    root = find_project_root()

    if result == "pass":
        status = "completed"
        if not checkpoint_name:
            gate_num = {
                "discover": 1, "plan": 2, "validate": 3, "architect": 4,
                "design": 5, "stories": 6, "build": 7, "test": 8,
                "review": 9, "retro": 10,
            }.get(phase, 0)
            checkpoint_name = f"praxis-gate-{gate_num}-{phase}"

        update_status(root, phase, status, checkpoint_name)
        create_checkpoint(checkpoint_name)
        print(f"✓ Gate PASSED for phase: {phase}")
    elif result == "fail":
        update_status(root, phase, "blocked")
        print(f"⚠ Gate FAILED for phase: {phase}")
    else:
        print(f"Unknown result: {result}. Use 'pass' or 'fail'.")
        sys.exit(1)


if __name__ == "__main__":
    main()
