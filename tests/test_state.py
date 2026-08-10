"""Behaviour of ``engine.state`` and ``engine.workspace``.

The property the step claims is "the engine is the single writer of
``status.yaml``", and half of it is checked here: every write goes
through this module, the clock it stamps with is injected, and a phase
or gate the framework does not define is refused rather than created.
The other half -- that no document tells a model to write the file --
is `consistency.py`, because prose is not testable from here.
"""

from __future__ import annotations

import pathlib
from collections.abc import Callable

import pytest
import yaml

from engine import state
from engine.config import ConfigError
from engine.workspace import Workspace, utc_now

Writer = Callable[[str, str], pathlib.Path]

FROZEN = "2026-08-09T12:00:00+00:00"

CONFIG = """
artifacts:
  output_dir: "_praxis-output"
  status_file: "_praxis-output/status.yaml"
"""

#: Gates the framework defines, restated so a test can name the edge.
LAST_GATE = 10
#: An arbitrary count, named so the assertion reads as a comparison.
FINDINGS = 2


@pytest.fixture
def ws(write: Writer, tmp_path: pathlib.Path) -> Workspace:
    """A workspace on a throwaway repository, with a frozen clock."""
    write("core/config.yaml", CONFIG)
    return Workspace.at(tmp_path, now=lambda: FROZEN)


def test_the_status_path_comes_from_configuration(
    ws: Workspace, tmp_path: pathlib.Path
) -> None:
    """Not hard-coded: config.yaml is the single source for it."""
    assert ws.status_path == tmp_path / "_praxis-output" / "status.yaml"


def test_a_missing_status_file_key_fails_by_name(
    write: Writer, tmp_path: pathlib.Path
) -> None:
    """No default path is invented when the key is absent (D-0064)."""
    write("core/config.yaml", "artifacts: {}\n")
    workspace = Workspace.at(tmp_path)
    with pytest.raises(ConfigError) as caught:
        _ = workspace.status_path
    assert "artifacts.status_file" in str(caught.value)


def test_the_real_clock_returns_a_second_precision_instant() -> None:
    """Read by people reconstructing events; microseconds are noise."""
    stamp = utc_now()
    assert stamp.endswith("+00:00")
    assert "." not in stamp


def test_a_fresh_project_holds_every_phase_and_every_gate() -> None:
    """A key that appears only once it has a value hides "not run"."""
    fresh = state.initial()
    assert set(fresh["phases"]) == set(state.PHASES)
    assert set(fresh["gates"]) == {f"gate_{n}" for n in state.GATES}
    assert all(
        entry["status"] == "not-started" for entry in fresh["phases"].values()
    )
    assert all(
        block["status"] == "unknown" for block in fresh["gates"].values()
    )


def test_loading_a_project_that_has_no_file_yet_starts_one(
    ws: Workspace,
) -> None:
    """The first write is how the output tree comes into existence."""
    assert not ws.status_path.exists()
    assert state.load(ws) == state.initial()


def test_an_empty_file_is_read_as_a_fresh_document(ws: Workspace) -> None:
    """A truncated write leaves an empty file, not a broken one."""
    ws.status_path.parent.mkdir(parents=True)
    ws.status_path.write_text("", encoding="utf-8")
    assert state.load(ws) == state.initial()


def test_a_file_that_is_not_a_mapping_is_refused(ws: Workspace) -> None:
    """Overwriting it would destroy a record nobody chose to discard."""
    ws.status_path.parent.mkdir(parents=True)
    ws.status_path.write_text("- one\n- two\n", encoding="utf-8")
    with pytest.raises(state.StateError) as caught:
        state.load(ws)
    assert "expected a mapping" in str(caught.value)


def test_saving_creates_the_output_tree(ws: Workspace) -> None:
    """The engine creates its own tree; nothing is copied into place."""
    written = state.save(ws, state.initial())
    assert written.is_file()
    assert yaml.safe_load(written.read_text(encoding="utf-8"))["phases"]


def test_a_completed_phase_is_stamped_with_the_injected_clock(
    ws: Workspace,
) -> None:
    """The clock is a parameter, so the output is testable."""
    document = state.set_phase(ws, "build", "completed")
    assert document["phases"]["build"]["completed_at"] == FROZEN
    assert document["current"]["phase"] == "build"


def test_an_unfinished_phase_carries_no_completion_stamp(
    ws: Workspace,
) -> None:
    """A timestamp on a phase still running is a false record."""
    document = state.set_phase(ws, "build", "in_progress")
    assert "completed_at" not in document["phases"]["build"]


def test_extra_fields_are_recorded_alongside_the_status(
    ws: Workspace,
) -> None:
    """Checkpoint and output travel with the phase they describe."""
    document = state.set_phase(
        ws, "test", "completed", checkpoint="praxis-gate-8", output="x.md"
    )
    assert document["phases"]["test"]["checkpoint"] == "praxis-gate-8"


def test_a_phase_the_engine_does_not_define_is_refused(
    ws: Workspace,
) -> None:
    """A typo that creates a phase key is invisible afterwards."""
    with pytest.raises(state.StateError) as caught:
        state.set_phase(ws, "buidl", "completed")
    assert "phase: found 'buidl'" in str(caught.value)
    assert not ws.status_path.exists()


def test_a_state_the_engine_does_not_define_is_refused(
    ws: Workspace,
) -> None:
    """`skipped` and `not-started` differ; `done` means neither."""
    with pytest.raises(state.StateError):
        state.set_phase(ws, "build", "done")


def test_a_gate_verdict_is_written_with_its_run_time(
    ws: Workspace,
) -> None:
    """This module writes a verdict; verdict.py computes one."""
    document = state.set_gate(ws, 7, status="fail", blocking_findings=FINDINGS)
    block = document["gates"]["gate_7"]
    assert block["status"] == "fail"
    assert block["blocking_findings"] == FINDINGS
    assert block["last_run"] == FROZEN


def test_an_unsupplied_verdict_field_keeps_its_unknown_default(
    ws: Workspace,
) -> None:
    """A gate that ran without reasons is not a gate with no key."""
    document = state.set_gate(ws, 1, status="pass")
    assert document["gates"]["gate_1"]["reasons"] == []


def test_a_gate_status_the_schema_does_not_define_is_refused(
    ws: Workspace,
) -> None:
    """The asymmetry `set_phase` did not have.

    A phase key nobody routes on is at least visible in the file. A
    valid `gate_N` key holding an invented status is not: routing reads
    it as neither pass nor fail and stops without saying why.
    """
    with pytest.raises(state.StateError) as caught:
        state.set_gate(ws, 7, status="banana")
    # One token, not two: TRY003 reads a multi-word subject at the
    # raise site as a sentence, and the other three subjects are
    # single words for the same reason.
    assert "gate_status: found 'banana'" in str(caught.value)
    assert not ws.status_path.exists()


def test_a_verdict_with_no_status_stays_unknown_rather_than_refused(
    ws: Workspace,
) -> None:
    """Why the check reads the merged block and not the keywords.

    `unknown` is a legal state, and it is the one the default carries.
    Validating the keywords would reject the very call that records a
    gate as not yet run.
    """
    document = state.set_gate(ws, 5, reasons=[])
    assert document["gates"]["gate_5"]["status"] == "unknown"


def test_a_supplied_run_time_is_not_overwritten_by_the_clock(
    ws: Workspace,
) -> None:
    """A verdict replayed from a record keeps the instant it happened.

    The guard is `is None` rather than `setdefault` because the
    unknown-gate default already carries `last_run: None`, so the key
    exists and setdefault would leave the None in place -- a verdict
    written with no run time reads as one that never ran.
    """
    earlier = "2026-01-01T00:00:00+00:00"
    document = state.set_gate(ws, 3, status="pass", last_run=earlier)
    assert document["gates"]["gate_3"]["last_run"] == earlier


def test_a_gate_outside_the_defined_range_is_refused(
    ws: Workspace,
) -> None:
    """Ten gates, named in guardrails.md; an eleventh routes nowhere."""
    with pytest.raises(state.StateError) as caught:
        state.set_gate(ws, LAST_GATE + 1, status="pass")
    assert "gate: found 11" in str(caught.value)


def test_two_writes_accumulate_rather_than_replace(
    ws: Workspace,
) -> None:
    """Read-modify-write: the second call must not lose the first."""
    state.set_phase(ws, "plan", "completed")
    document = state.set_gate(ws, 2, status="pass")
    assert document["phases"]["plan"]["status"] == "completed"
    assert document["gates"]["gate_2"]["status"] == "pass"


def test_the_engine_is_the_only_module_that_writes_the_status_file(
    real_repo: pathlib.Path,
) -> None:
    """The half of "single writer" that code can check.

    Every write goes through ``state.save``. This asserts no other
    engine module opens the file for writing -- the prose half, that
    no document instructs a model to do it, is `consistency.py`.

    A module counts as reaching the file if it names ``status_path`` or
    the literal file name, because composing the path by hand is the
    obvious way around a check that only knows the accessor. It counts
    as writing if any of four APIs appears, not just ``write_text``:
    ``verdict.py`` arrives at step 5 and could persist with ``open``,
    ``write_bytes`` or a ``safe_dump`` to a stream, and pass a test that
    only knew one of them. ``rglob``, so a future ``engine/`` package
    cannot hide a writer one directory down.

    ``workspace.py`` is the deliberate near-miss: it *provides* the
    path, so the rule is "reaches the file **and** writes", and a test
    that failed on reference alone would have to grant it an exemption
    -- which is the check turning back into a list of allowed files.
    """
    reaches = ("status_path", "status.yaml")
    writes = ("write_text", "write_bytes", "open(", "safe_dump")
    sources = {
        path: path.read_text(encoding="utf-8")
        for path in sorted((real_repo / "engine").rglob("*.py"))
    }
    writers = [
        path.name
        for path, text in sources.items()
        if any(name in text for name in reaches)
        and any(api in text for api in writes)
    ]
    assert writers == ["state.py"]
    referenced = [
        path.name
        for path, text in sources.items()
        if any(name in text for name in reaches)
    ]
    assert referenced == ["state.py", "workspace.py"]


def test_init_creates_the_whole_output_tree(ws: Workspace) -> None:
    """The engine creates what the repository stopped shipping.

    Ladder step 4 removed `_praxis-output/` from version control, and
    the eight committed README files went with it. A workflow told to
    write into `discovery/` on a consumer's machine would have failed
    on a directory nobody creates -- the silent half of that blast
    radius, closed here rather than discovered there.
    """
    written = state.init(ws, name="Demo")
    assert written == ws.status_path
    output = ws.status_path.parent
    for folder in state.OUTPUT_DIRS:
        assert (output / folder).is_dir(), folder
    document = state.load(ws)
    assert document["project"]["name"] == "Demo"


def test_init_run_twice_keeps_the_record(ws: Workspace) -> None:
    """A command that can only be run once loses the second runner."""
    state.init(ws, name="Demo")
    state.set_phase(ws, "plan", "completed")
    state.init(ws, name="Ignored")
    document = state.load(ws)
    assert document["project"]["name"] == "Demo"
    assert document["phases"]["plan"]["status"] == "completed"


def test_the_entry_point_creates_the_tree_under_the_cwd(
    write: Writer,
    tmp_path: pathlib.Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """`python -m engine.state` is what replaced copying the tree."""
    write("core/config.yaml", CONFIG)
    monkeypatch.chdir(tmp_path)
    assert state.main() == 0
    assert (tmp_path / "_praxis-output" / "status.yaml").is_file()
    assert "status.yaml" in capsys.readouterr().out
