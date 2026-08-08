"""Every gate the framework runs on itself, in one command.

``pyproject.toml`` lists the toolchain in a comment, and a list in a
comment is a list somebody executes from memory. Running them by hand
is how a gate gets skipped without anyone deciding to skip it -- and
two of them only produce correct output with an argument nobody would
guess: ``complexipy`` crashes on the Windows console unless
``PYTHONIOENCODING`` is set, and every tool is invoked through
``python -m`` because ``uv`` is not always on the PATH. This module is
where those facts stop being remembered and start being executed.
D-0048: the toolchain is installed and run, not declared.

Three states, the same three the framework defines for any gate in
``docs/design/guardrails.md``:

* **binding** -- a non-zero exit fails the run.
* **report** -- run and shown, never judged. ``radon`` is here because
  no threshold is configured for it; it is a second opinion on
  cyclomatic complexity, and a threshold nobody set is reported rather
  than invented (D-0020).
* **unavailable** -- declared, not yet wired, and printed as such.
  ``cosmic-ray`` has no session configuration yet. Leaving it out of
  the list entirely would make "every gate passed" true by omission,
  which is the failure this whole file exists to prevent.

Nothing here resolves its own inputs: the interpreter and the process
runner are parameters, so a test can enumerate and drive every gate
without launching one. That is the rule the engine follows generally,
and this is the first module written under it.
"""

from __future__ import annotations

import dataclasses
import os
import pathlib

# nosec B404: the only call site below runs a literal table from this
# file. The import is what this module is for.
import subprocess  # nosec B404
import sys
from collections.abc import Callable, Mapping, Sequence

#: Executes one command and returns its exit status.
Runner = Callable[[Sequence[str], Mapping[str, str]], int]

#: Exit status stood in for a gate that was never executed.
NOT_RUN = -1
#: Exit status for a gate whose executable is not installed. 127 is
#: the shell's own code for "command not found", so the number needs
#: no local convention to read. It is a failure, not a fourth state:
#: a gate that could not run did not pass, and calling it anything
#: softer is the omission this module exists to prevent.
NOT_INSTALLED = 127

MAX_COMPLEXITY = "15"
#: Width of the separator printed before each gate runs.
BANNER_WIDTH = 72
#: The packages every path-taking gate is pointed at. Adding a package
#: means editing this line, not remembering to add it in six places.
SOURCES = ("tools", "engine")


@dataclasses.dataclass(frozen=True)
class Gate:
    """One command, and how its result is to be read."""

    name: str
    argv: tuple[str, ...]
    env: tuple[tuple[str, str], ...] = ()
    binding: bool = True
    unavailable: str = ""


def console_script(python: str, name: str) -> str:
    """Return a console script installed beside an interpreter.

    Most of the toolchain runs as ``python -m name``, which needs no
    PATH and no shell. ``complexipy`` cannot: it is a package with no
    ``__main__``, so ``-m`` fails with an error whose first line looks
    enough like a version banner to be misread as success. For those,
    the entry point is the script next to the interpreter, carrying
    the interpreter's own suffix so this works on both platforms.

    Args:
        python: Path to the interpreter that owns the toolchain.
        name: The console script's base name.

    Returns:
        An absolute path to the script.
    """
    exe = pathlib.Path(python)
    return str(exe.with_name(name + exe.suffix))


def gates(python: str) -> tuple[Gate, ...]:
    """Return every gate, bound to an interpreter.

    Args:
        python: Path to the interpreter that owns the toolchain.

    Returns:
        The gates in the order they are run: cheap and syntactic
        first, so a typo is reported before the slow security and
        test gates have spent a minute confirming it.
    """
    py = (python, "-m")
    return (
        Gate("ruff check", (*py, "ruff", "check", ".")),
        Gate("ruff format", (*py, "ruff", "format", "--check", ".")),
        Gate("mypy --strict", (*py, "mypy")),
        Gate(
            "complexipy",
            (
                console_script(python, "complexipy"),
                "-mx",
                MAX_COMPLEXITY,
                *SOURCES,
            ),
            # Prints a check mark per function; cp1252 cannot encode
            # it, and the UnicodeEncodeError looks like a real failure.
            (("PYTHONIOENCODING", "utf-8"),),
        ),
        Gate(
            # `-n C` lists only blocks at rank C or worse, so a healthy
            # run printed nothing and silence was indistinguishable
            # from the tool not running at all.
            #
            # `--total-average`, not `-a`: `-a` averages the blocks it
            # *displayed*, which under this filter is none, so it stays
            # silent for exactly the runs worth reporting.
            # `--total-average` averages everything analysed and prints
            # the block count with it -- and a count that ever reads 0
            # is the check announcing it has stopped covering anything.
            "radon cyclomatic",
            (*py, "radon", "cc", "-s", "--total-average", "-n", "C", *SOURCES),
            binding=False,
        ),
        Gate(
            "pylint duplicate-code",
            (
                *py,
                "pylint",
                "--disable=all",
                "--enable=duplicate-code",
                *SOURCES,
            ),
        ),
        Gate("bandit", (*py, "bandit", "-q", "-r", *SOURCES)),
        Gate("pip-audit", (*py, "pip_audit")),
        Gate("pytest + coverage", (*py, "pytest", "-q")),
        Gate("check-docs", (python, "tools/check-docs.py")),
        Gate(
            "cosmic-ray mutation",
            (),
            unavailable="no session configuration yet; ladder step 22",
        ),
    )


def subprocess_runner(argv: Sequence[str], env: Mapping[str, str]) -> int:
    """Run one command in a copy of this environment.

    A missing executable is reported and scored, never raised. The
    interpreter this runs under owns the toolchain, and when it does
    not -- ``python -m engine.gates`` outside the project environment
    is the easy mistake -- the first gate whose entry point is an
    absolute path raised ``FileNotFoundError`` out of the loop. The
    run died mid-way and printed no verdict at all, so nothing
    distinguished an aborted run from one nobody read to the end.
    That is a worse failure than the gate itself: a reporter that can
    die halfway is not a reporter.

    Args:
        argv: The command and its arguments.
        env: Variables added on top of the current environment.

    Returns:
        The command's exit status, or :data:`NOT_INSTALLED`.
    """
    merged = {**os.environ, **env}
    try:
        # S603: argv comes from `gates` above, which is a literal
        # table in this file. No part of it is built from input.
        completed = subprocess.run(  # noqa: S603  # nosec B603
            list(argv), env=merged, check=False
        )
    except FileNotFoundError:
        print(f"executable not found: {argv[0]}", flush=True)
        return NOT_INSTALLED
    return completed.returncode


def banner(gate: Gate, width: int = BANNER_WIDTH) -> str:
    """Return the separator that introduces a gate's own output.

    Ten tools write to the same stream one after another, in ten
    different formats, and several of them say nothing at all when
    they are happy. Without a marker a reader cannot tell whose output
    they are looking at, or whether a blank stretch belongs to the tool
    above or the one below.

    ASCII only, deliberately. This runner exists partly because
    ``complexipy`` crashes on the Windows console over one non-cp1252
    character; printing box-drawing characters here would reproduce
    the defect in the thing built to contain it.

    Args:
        gate: The gate about to run.
        width: Total width of the line.

    Returns:
        A single line, e.g. ``---- ruff check --------``.
    """
    label = f"---- {gate.name} "
    return label + "-" * max(width - len(label), 4)


def run(
    to_run: Sequence[Gate],
    runner: Runner,
    announce: Callable[[Gate], None] | None = None,
) -> list[tuple[Gate, int]]:
    """Execute every available gate and collect its status.

    Args:
        to_run: The gates to execute.
        runner: What actually executes a command.
        announce: Called before each gate, including the unavailable
            ones, so the reader sees the same list the summary does.

    Returns:
        One ``(gate, status)`` pair per gate, in order. An unavailable
        gate is never executed and carries :data:`NOT_RUN`.
    """
    results: list[tuple[Gate, int]] = []
    for gate in to_run:
        if announce is not None:
            announce(gate)
        if gate.unavailable:
            results.append((gate, NOT_RUN))
            continue
        results.append((gate, runner(gate.argv, dict(gate.env))))
    return results


def verdict(results: Sequence[tuple[Gate, int]]) -> list[str]:
    """Summarise a run, one line per gate plus a total.

    Args:
        results: What :func:`run` returned.

    Returns:
        Lines to print, in order.
    """
    lines: list[str] = []
    failed = 0
    for gate, status in results:
        if gate.unavailable:
            lines.append(f"{'unavail':>8}  {gate.name} -- {gate.unavailable}")
        elif not gate.binding:
            lines.append(f"{'report':>8}  {gate.name}")
        elif status == 0:
            lines.append(f"{'pass':>8}  {gate.name}")
        else:
            failed += 1
            lines.append(f"{'FAIL':>8}  {gate.name} (exit {status})")
    lines.append(f"\n{failed} failing of {len(results)} gates.")
    return lines


def main(python: str | None = None, runner: Runner | None = None) -> int:
    """Run every gate and report.

    Args:
        python: Interpreter owning the toolchain; this one by default.
        runner: What executes a command; real subprocesses by default.

    Returns:
        1 if any binding gate failed, otherwise 0.
    """
    to_run = gates(python or sys.executable)

    def announce(gate: Gate) -> None:
        # Flushed, or every banner arrives at exit. A subprocess
        # writes to the OS handle directly while this process buffers
        # its own stdout, so without the flush the separators print
        # after all ten tools have finished -- correct text, useless
        # order, and the reader is back to guessing whose output is
        # whose. Interleaving two writers means flushing the slow one.
        print(f"\n{banner(gate)}", flush=True)

    results = run(to_run, runner or subprocess_runner, announce)
    print(f"\n{'=' * BANNER_WIDTH}", flush=True)
    for line in verdict(results):
        print(line)
    failures = [
        gate
        for gate, status in results
        if gate.binding and not gate.unavailable and status != 0
    ]
    return 1 if failures else 0


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
