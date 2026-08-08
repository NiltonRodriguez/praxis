"""Behaviour of ``engine.gates``.

The runner exists so that no gate is skipped by accident, so the tests
that matter are the ones about completeness and about what a failure
does -- not about any particular tool. Nothing here launches a real
process except the one test that has to: the runner is a parameter,
which is what makes the rest of this file fast and honest.
"""

from __future__ import annotations

import pathlib
import sys
from collections.abc import Mapping, Sequence

import pytest

from engine import gates as g

#: An interpreter path that is obviously not one, so a test that leaks
#: into a real subprocess fails loudly instead of running something.
FAKE_PY = "/nonexistent/python"

#: Gates in the hand-built verdict below, one per state.
THREE_STATES = 3
#: An exit status no tool produces by accident.
DISTINCTIVE_EXIT = 7


class Spy:
    """A runner that records calls and returns a scripted status."""

    def __init__(self, status: int = 0, failing: str = "") -> None:
        """Fail only the gate whose argv contains ``failing``."""
        self.status = status
        self.failing = failing
        self.calls: list[tuple[tuple[str, ...], dict[str, str]]] = []

    def __call__(self, argv: Sequence[str], env: Mapping[str, str]) -> int:
        """Record the call and return the scripted status."""
        self.calls.append((tuple(argv), dict(env)))
        if self.failing and self.failing in argv:
            return self.status
        return 0


def test_every_gate_names_itself_and_a_command() -> None:
    """A nameless gate cannot be reported; nor can a silent one."""
    for gate in g.gates(FAKE_PY):
        assert gate.name
        assert bool(gate.argv) != bool(gate.unavailable)


def test_every_runnable_gate_uses_the_interpreter_it_was_given() -> None:
    """Nothing resolves its interpreter, so nothing needs the PATH."""
    beside = str(pathlib.PurePath(FAKE_PY).parent)
    for gate in g.gates(FAKE_PY):
        if gate.argv:
            assert gate.argv[0] == FAKE_PY or gate.argv[0].startswith(beside)


def test_a_console_script_sits_beside_the_interpreter() -> None:
    """Complexipy has no ``__main__``, so ``-m`` cannot reach it.

    It failed with a message whose first line is the interpreter path,
    which reads like a version banner when a probe truncates it. The
    suffix is copied from the interpreter so the same call works where
    executables carry one and where they do not.
    """
    assert g.console_script("/opt/venv/bin/python", "complexipy") == str(
        pathlib.PurePath("/opt/venv/bin/complexipy")
    )
    windows = g.console_script(r"C:\venv\Scripts\python.exe", "complexipy")
    assert windows.endswith("complexipy.exe")


def test_the_toolchain_in_pyproject_is_the_list_that_runs() -> None:
    """Each gate documented in the runbook has an entry here.

    The runbook comment at the top of ``pyproject.toml`` is what a
    reader trusts. If the two lists drift, the comment becomes the
    third place the toolchain is written down and the first place it
    is wrong.
    """
    named = {gate.name for gate in g.gates(FAKE_PY)}
    for expected in (
        "ruff check",
        "ruff format",
        "mypy --strict",
        "complexipy",
        "radon cyclomatic",
        "pylint duplicate-code",
        "bandit",
        "pip-audit",
        "pytest + coverage",
        "check-docs",
        "cosmic-ray mutation",
    ):
        assert expected in named


def test_complexipy_carries_the_encoding_it_needs() -> None:
    """The Windows crash is configuration here, not a memory."""
    found = [gt for gt in g.gates(FAKE_PY) if gt.name == "complexipy"]
    assert dict(found[0].env)["PYTHONIOENCODING"] == "utf-8"


def test_a_banner_names_its_gate_and_stays_ascii() -> None:
    """Ten formats on one stream, and several say nothing when happy.

    ASCII only: this runner exists partly because one non-cp1252
    character crashes complexipy on the Windows console, so printing
    box-drawing characters would reproduce the defect it contains.
    """
    line = g.banner(g.Gate("ruff check", ("x",)))
    assert "ruff check" in line
    assert line.startswith("----")
    assert len(line) == g.BANNER_WIDTH
    assert line.isascii()


def test_a_long_gate_name_still_gets_a_visible_separator() -> None:
    """The banner never collapses to bare text when the name is wide."""
    line = g.banner(g.Gate("n" * (g.BANNER_WIDTH + 10), ("x",)))
    assert line.endswith("----")


def test_every_gate_is_announced_including_the_unavailable_ones() -> None:
    """The reader must see the same list the summary reports."""
    seen: list[str] = []
    to_run = g.gates(FAKE_PY)
    g.run(to_run, Spy(), lambda gate: seen.append(gate.name))
    assert seen == [gate.name for gate in to_run]


def test_run_executes_each_available_gate_once_in_order() -> None:
    """Cheap and syntactic first: a typo reported before a minute."""
    spy = Spy()
    to_run = g.gates(FAKE_PY)
    results = g.run(to_run, spy)
    assert len(results) == len(to_run)
    assert len(spy.calls) == len([t for t in to_run if t.argv])
    assert spy.calls[0][0] == to_run[0].argv


def test_an_unavailable_gate_is_listed_but_never_executed() -> None:
    """Leaving it out would make "all green" true by omission."""
    declared = g.Gate("not wired", (), unavailable="no config yet")
    spy = Spy()
    results = g.run([declared], spy)
    assert results == [(declared, g.NOT_RUN)]
    assert spy.calls == []


def test_a_failing_binding_gate_fails_the_run() -> None:
    """That is what binding means."""
    spy = Spy(status=1, failing="ruff")
    assert g.main(FAKE_PY, spy) == 1


def test_a_failing_report_gate_does_not_fail_the_run() -> None:
    """A threshold nobody configured is shown, never invented."""
    spy = Spy(status=1, failing="radon")
    assert g.main(FAKE_PY, spy) == 0


def test_a_clean_run_returns_zero(
    capsys: pytest.CaptureFixture[str],
) -> None:
    """And says how many gates that verdict covers."""
    assert g.main(FAKE_PY, Spy()) == 0
    out = capsys.readouterr().out
    assert "0 failing of" in out
    assert "unavail" in out


def test_the_verdict_distinguishes_the_three_states() -> None:
    """pass, FAIL and report never collapse into one another."""
    binding = g.Gate("binding", ("x",))
    reporting = g.Gate("reporting", ("x",), binding=False)
    missing = g.Gate("missing", (), unavailable="not wired")
    lines = g.verdict([(binding, 2), (reporting, 2), (missing, g.NOT_RUN)])
    assert "FAIL" in lines[0]
    assert "exit 2" in lines[0]
    assert lines[1].strip().startswith("report")
    assert "not wired" in lines[2]
    assert f"1 failing of {THREE_STATES}" in lines[3]


def test_the_subprocess_runner_reports_a_real_exit_status() -> None:
    """The one test that launches a process, because it is the seam."""
    assert g.subprocess_runner([sys.executable, "-c", ""], {}) == 0
    code = f"raise SystemExit({DISTINCTIVE_EXIT})"
    status = g.subprocess_runner([sys.executable, "-c", code], {})
    assert status == DISTINCTIVE_EXIT


def test_a_missing_executable_is_scored_not_raised(
    capsys: pytest.CaptureFixture[str],
) -> None:
    """A gate that cannot run must not take the verdict down with it."""
    status = g.subprocess_runner(["no-such-tool-anywhere"], {})
    assert status == g.NOT_INSTALLED
    assert "executable not found" in capsys.readouterr().out


def test_a_run_survives_a_missing_executable_and_still_reports() -> None:
    """The failure that mattered: an aborted run printed no verdict."""
    to_run = (
        g.Gate("present", (sys.executable, "-c", "")),
        g.Gate("absent", ("no-such-tool-anywhere",)),
    )
    results = g.run(to_run, g.subprocess_runner)
    lines = g.verdict(results)
    assert [status for _, status in results] == [0, g.NOT_INSTALLED]
    assert f"FAIL  absent (exit {g.NOT_INSTALLED})" in lines[1]
    assert "1 failing of 2 gates" in lines[2]
