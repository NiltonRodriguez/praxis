"""The only module that writes ``status.yaml``.

Every phase result, every gate verdict and every routing decision the
framework produces ends up in one file, and until now the instruction
to write it lived in nine documents a model executes. A verdict another
process can overwrite is not a verdict, so ``verdict.py`` at ladder
step 5 and ``doctor`` at step 6 both rest on this being the single
writer. D-0028.

**The initial shape is code, not a template.** It used to be the
versioned ``_praxis-output/status.yaml``, which the same step removes
from version control: that file was simultaneously the artifact and
the template for creating it. A template is copyable, and anything
copyable can be filled in by hand -- which makes "single writer" a
convention rather than a fact. :func:`initial` is what the engine
creates, and there is nothing else to copy. D-0043: an artifact exists
only if something computes it.

**Comments do not survive a write, and that is accepted.** ``yaml``
round-trips values, not layout, so the schema comments the old file
carried are gone. They duplicated the schema in ``core/helpers.md``,
and from this step the file is not versioned, so nobody reads it in a
diff. Documentation inside an artifact nobody reviews is documentation
without a reader. The alternative was a round-trip parser as a new
dependency, to preserve comments in a machine-owned file.

The phase and gate names live here because nothing else holds the full
list: ``config.yaml`` enumerates only the phases each level *skips*,
and ``transitions.yaml`` -- which will own the sequence -- arrives at
step 9. When it does, this constant becomes derived rather than
declared.
"""

from __future__ import annotations

import pathlib
from typing import Any

import yaml

from engine.workspace import Workspace

#: The cycle, in order. Derived from transitions.yaml at ladder step 9.
PHASES: tuple[str, ...] = (
    "discover",
    "plan",
    "validate",
    "architect",
    "design",
    "stories",
    "build",
    "test",
    "review",
    "retro",
)

#: Gate numbers the framework defines, in guardrails.md.
GATES: tuple[int, ...] = tuple(range(1, 11))

#: Phase states. `skipped` is distinct from `not-started` on purpose:
#: a tier that skips a phase decided to, and a phase nobody reached
#: did not. Collapsing them loses the only evidence that the tier
#: rules ran at all.
PHASE_STATES = (
    "not-started",
    "in_progress",
    "completed",
    "blocked",
    "skipped",
)

#: Gate states, from the schema in ``core/helpers.md``. Validated for
#: the same reason phases are, and the asymmetry was a real defect:
#: ``set_phase`` rejected an unknown state while ``set_gate`` wrote
#: whatever it was handed. A phase key nobody routes on is visible in
#: the file; a *valid* gate key holding an invalid status is not, and
#: routing reads it as neither pass nor fail.
GATE_STATES: tuple[str, ...] = ("pass", "fail", "blocked", "unknown")

#: Directories the framework's workflows write into, relative to
#: ``artifacts.output_dir``. They were eight committed ``README.md``
#: files until ladder step 4 took the output tree out of version
#: control (D-0060): the repository holds the framework, not a sample
#: project. Something still has to create them, and after the deletion
#: the only honest candidate is the engine -- a workflow told to write
#: ``discovery/brief.md`` into a directory that does not exist fails on
#: the consumer's machine, which is the silent half of a blast radius.
#:
#: Declared here and derived from ``transitions.yaml`` at step 9, when
#: the phase table knows which phase produces which artifact.
OUTPUT_DIRS: tuple[str, ...] = (
    "architecture/adrs",
    "audit",
    "design",
    "discovery",
    "planning",
    "retro",
    "reviews",
    "stories/epics",
)

#: What a gate reads before it has been computed. `unknown` is not a
#: failure and not a pass -- D-0020 forbids inventing a measurement,
#: and a gate that has not run has not produced one.
UNKNOWN_GATE: dict[str, Any] = {
    "status": "unknown",
    "last_run": None,
    "reasons": [],
}


class StateError(Exception):
    """A write that would put ``status.yaml`` in an undefined state.

    The message is assembled here, like :class:`~engine.config.
    ConfigError`, so every refusal names the same three things: what
    was being set, what arrived, and what was expected. A refusal that
    only says "invalid" sends the reader back to the source.
    """

    def __init__(self, subject: str, found: object, expected: object) -> None:
        """Build the message from its parts.

        Args:
            subject: What was being written.
            found: The value that was refused.
            expected: What would have been accepted.
        """
        self.subject = subject
        self.found = found
        super().__init__(f"{subject}: found {found!r}, expected {expected}")


def initial(name: str = "") -> dict[str, Any]:
    """Return the structure a new project starts from.

    Args:
        name: Project name, blank when not yet known.

    Returns:
        A fresh status document. Every phase and every gate is present
        from the start: a key that appears only once it has a value
        makes "not run" and "not modelled" indistinguishable.
    """
    return {
        "project": {
            "name": name,
            "level": "auto",
            "started": "",
            "last_session": "",
        },
        "phases": {phase: {"status": "not-started"} for phase in PHASES},
        "current": {"phase": "", "agent": "", "story": ""},
        "metrics": {
            "stories_total": 0,
            "stories_completed": 0,
            "test_coverage": 0,
            "security_findings": 0,
            "gates_passed": 0,
            "canvas_updates": 0,
            "sync_1_count": 0,
            "sync_2_count": 0,
        },
        "gates": {f"gate_{n}": dict(UNKNOWN_GATE) for n in GATES},
        "routing": {"next_command": None, "computed_at": None},
        "last_classification": {},
        "quick_tasks": [],
        "specs": [],
    }


def init(ws: Workspace, name: str = "") -> pathlib.Path:
    """Create the output tree and its status document.

    Idempotent: running it on an existing project creates the missing
    directories and leaves the status document alone. That matters
    more than it sounds -- the alternative is a command a consumer can
    only run once, which means the first person to run it twice loses
    their record.

    Args:
        ws: The workspace to create the tree in.
        name: Project name to record.

    Returns:
        The path of the status document.
    """
    output = ws.root / ws.config.require("artifacts.output_dir", str)
    for folder in OUTPUT_DIRS:
        (output / folder).mkdir(parents=True, exist_ok=True)
    if ws.status_path.is_file():
        return ws.status_path
    return save(ws, initial(name))


def load(ws: Workspace) -> dict[str, Any]:
    """Read the status document, or start one.

    A missing file is not an error: the first write to a fresh project
    is how the tree comes into existence. A file that exists and does
    not parse to a mapping is an error, because overwriting it would
    destroy a record nobody asked to discard.

    Args:
        ws: The workspace to read from.

    Returns:
        The status document.

    Raises:
        StateError: The file exists but is not a YAML mapping.
    """
    path = ws.status_path
    if not path.is_file():
        return initial()
    parsed = yaml.safe_load(path.read_text(encoding="utf-8"))
    if parsed is None:
        return initial()
    if not isinstance(parsed, dict):
        raise StateError(str(path), type(parsed).__name__, "a mapping")
    return parsed


def save(ws: Workspace, status: dict[str, Any]) -> pathlib.Path:
    """Write the status document, creating its directory if needed.

    Args:
        ws: The workspace to write to.
        status: The document to write.

    Returns:
        The path written.
    """
    path = ws.status_path
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        yaml.safe_dump(status, sort_keys=False, allow_unicode=True),
        encoding="utf-8",
    )
    return path


def set_phase(
    ws: Workspace, phase: str, status: str, **fields: Any
) -> dict[str, Any]:
    """Record the outcome of one phase.

    Args:
        ws: The workspace.
        phase: Phase name; must be one of :data:`PHASES`.
        status: One of :data:`PHASE_STATES`.
        **fields: Extra keys to record, such as ``checkpoint`` or
            ``output``.

    Returns:
        The document as written.

    Raises:
        StateError: The phase or the state is not one the engine
            defines. Rejected rather than accepted, because a typo
            that creates a new phase key is invisible afterwards --
            the file would simply hold a phase nothing routes on.
    """
    if phase not in PHASES:
        raise StateError("phase", phase, PHASES)
    if status not in PHASE_STATES:
        raise StateError("state", status, PHASE_STATES)
    document = load(ws)
    entry = {"status": status, **fields}
    if status == "completed":
        entry.setdefault("completed_at", ws.now())
    document.setdefault("phases", {})[phase] = entry
    document.setdefault("current", {})["phase"] = phase
    save(ws, document)
    return document


def main() -> int:
    """Create the output tree under the current directory.

    The one place in this module that resolves anything for itself,
    and that is what rule 4 of D-0065 permits: the entry point
    composes, everything below it receives. ``python -m engine.state``
    is what the README tells a consumer to run in place of copying
    ``_praxis-output/`` out of this repository.

    Returns:
        0. There is no failure mode that is not an exception.
    """
    workspace = Workspace.at(pathlib.Path.cwd())
    print(init(workspace))
    return 0


def set_gate(ws: Workspace, gate: int, **verdict: Any) -> dict[str, Any]:
    """Record a gate verdict computed elsewhere.

    This module writes the verdict; it never decides one. The
    computation lands in ``verdict.py`` at ladder step 5, and keeping
    the two apart is what lets a verdict be recomputed from its inputs
    and compared with what was stored.

    **Narrower than the script it replaces, on purpose.**
    ``gate-verdict.sh`` also sets ``phases.{name}.status`` from the
    verdict and increments ``metrics.gates_passed``. Neither moves here:
    the phase mapping is a rule, and the counter needs to know whether
    the gate was *already* passing -- the script does not ask, so a gate
    rerun inflates it. Both are computation, so both belong to
    ``verdict.py`` at step 5, and until then this writer is knowingly
    partial rather than quietly so.

    Args:
        ws: The workspace.
        gate: Gate number, 1 to 10.
        **verdict: Fields of the verdict block, per
            ``core/helpers.md#gate-verdict-schema``.

    Returns:
        The document as written.

    Raises:
        StateError: The gate number or the resulting status is not one
            the framework defines.
    """
    if gate not in GATES:
        raise StateError("gate", gate, GATES)
    document = load(ws)
    block = {**UNKNOWN_GATE, **verdict}
    # Checked on the merged block rather than on `verdict`, so that
    # omitting the status keeps UNKNOWN_GATE's "unknown" -- which is a
    # legal state -- instead of being rejected for not being passed in.
    if block["status"] not in GATE_STATES:
        raise StateError("gate_status", block["status"], GATE_STATES)
    # Not setdefault: UNKNOWN_GATE already carries `last_run: None`,
    # so the key exists and setdefault leaves the None in place. A
    # verdict written without its run time reads as never run.
    if block.get("last_run") is None:
        block["last_run"] = ws.now()
    document.setdefault("gates", {})[f"gate_{gate}"] = block
    save(ws, document)
    return document


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
