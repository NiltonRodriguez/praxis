"""Behaviour of ``tools/consistency.py``.

The semantic checks are the ones with no parser behind them: they
assert that a document which is well-formed is also still true. Each
test builds a throwaway repository that is wrong in exactly one way,
because a check that fires on a repository wrong in five ways has not
been shown to detect any particular one of them.
"""

from __future__ import annotations

import pathlib
from collections.abc import Callable

import consistency
import pytest

Writer = Callable[[str, str], pathlib.Path]

#: Checks `run` reports, one per entry in its return list.
SEMANTIC_CHECKS = 4
#: A value in NOT_DISK_CLAIMS, used to show the exemption is real.
A_TARGET_NOT_A_COUNT = 12

#: Counts that make every DECLARED pattern resolve against disk. The
#: repository built below contains exactly one of each thing named.
TRUE_CLAIMS = """
The suite ships 1 TOML commands, 1 agents, 1 workflows,
1 templates and 1 governance files.
"""


@pytest.fixture
def repo(write: Writer, tmp_path: pathlib.Path) -> pathlib.Path:
    """A minimal repository that every consistency check passes."""
    write(".gemini/commands/one.toml", "prompt = 'x'\n")
    write("core/agents/one.md", "# Agent\n")
    write("core/workflows/one.md", "# Workflow\n")
    write("core/templates/one.md", "# Template\n")
    write("core/governance/one.md", "# Governance\n")
    write("docs/mvp.md", f"# MVP\n{TRUE_CLAIMS}\n_praxis/ moved.\n")
    write("docs/design/harness-adapters.md", "# H\n_praxis/ moved.\n")
    write("docs/design/deterministic-engine.md", "# E\n_praxis/ moved.\n")
    write("README.md", "# README\n")
    write("pyproject.toml", '[tool.ruff]\nextend-exclude = [".gemini"]\n')
    return tmp_path


def test_a_clean_repository_passes_every_check(
    repo: pathlib.Path,
) -> None:
    """All four checks agree on a repository built to be consistent."""
    results = consistency.run(repo)
    assert len(results) == SEMANTIC_CHECKS
    assert all(ok for _, ok, _ in results), [
        (name, detail) for name, ok, detail in results if not ok
    ]


def test_readable_lines_skips_fenced_code(write: Writer) -> None:
    """A transcript may show a wrong value as the defect it explains."""
    path = write("a.md", "before\n```\n11 agents\n```\nafter\n")
    text = [line for _, line in consistency.readable_lines(path)]
    assert "11 agents" not in text
    assert text == ["before", "after"]


def test_readable_lines_keeps_mermaid_fences(write: Writer) -> None:
    """A diagram asserts what the system looks like; it is read."""
    path = write("a.md", "```mermaid\ngraph TD\n  A[11 agents]\n```\n")
    text = [line for _, line in consistency.readable_lines(path)]
    assert any("11 agents" in line for line in text)


def test_readable_lines_numbers_from_one(write: Writer) -> None:
    """Locations are 1-indexed so they match what an editor shows."""
    path = write("a.md", "first\nsecond\n")
    assert consistency.readable_lines(path) == [(1, "first"), (2, "second")]


def test_scanned_files_covers_the_authored_surfaces(
    repo: pathlib.Path,
) -> None:
    """docs, core, benchmark, the README and pyproject, and no more."""
    scanned = consistency.scanned_files(repo)
    names = {p.relative_to(repo).as_posix() for p in scanned}
    assert "docs/mvp.md" in names
    assert "core/agents/one.md" in names
    assert "README.md" in names
    assert "pyproject.toml" in names
    assert not any(n.startswith(".gemini") for n in names)


def test_scanned_files_tolerates_a_missing_directory(
    write: Writer, tmp_path: pathlib.Path
) -> None:
    """A repository without benchmark/ is scanned, not crashed."""
    write("docs/a.md", "# A\n")
    names = {p.name for p in consistency.scanned_files(tmp_path)}
    assert names == {"a.md"}


def test_retired_value_outside_its_record_fails(
    repo: pathlib.Path, write: Writer
) -> None:
    """A superseded number stated as current is named with its line."""
    write("docs/design/adapters.md", "# A\nThe suite has 17 skills.\n")
    _, ok, detail = consistency.check_retired(repo)
    assert not ok
    assert "docs/design/adapters.md:2" in detail
    assert "17 skills" in detail


def test_retired_value_inside_its_record_passes(
    repo: pathlib.Path, write: Writer
) -> None:
    """The document recording a retirement may name what it retired."""
    write("docs/decisions.md", "# D\nWas 17 skills; now 19.\n")
    _, ok, _ = consistency.check_retired(repo)
    assert ok


def test_retired_findings_are_counted_not_dropped(
    repo: pathlib.Path, write: Writer
) -> None:
    """Past the inline limit the rest are summarised, never hidden."""
    write("docs/design/many.md", "17 skills\n" * 10)
    _, ok, detail = consistency.check_retired(repo)
    assert not ok
    assert f"(+{10 - consistency.SHOWN} more)" in detail


def test_a_document_that_dropped_the_prior_state_fails(
    repo: pathlib.Path, write: Writer
) -> None:
    """The mirror check: a substitution that flattened history."""
    write("docs/mvp.md", f"# MVP\n{TRUE_CLAIMS}\ncore/ moved.\n")
    _, ok, detail = consistency.check_required(repo)
    assert not ok
    assert "mvp.md" in detail
    assert "_praxis/" in detail


def test_a_required_document_missing_from_disk_fails(
    repo: pathlib.Path,
) -> None:
    """Deleting the record is not a way to satisfy the check."""
    (repo / "docs" / "mvp.md").unlink()
    _, ok, detail = consistency.check_required(repo)
    assert not ok
    assert "not on disk" in detail


def test_a_count_that_matches_nothing_on_disk_fails(
    repo: pathlib.Path, write: Writer
) -> None:
    """A number right once and now right about nothing."""
    write("docs/stale.md", "The suite ships 7 agents.\n")
    _, ok, detail = consistency.check_declared(repo)
    assert not ok
    assert "states 7" in detail
    assert "core/agents=1" in detail


def test_a_pattern_that_matches_no_claim_at_all_fails(
    write: Writer, tmp_path: pathlib.Path
) -> None:
    """A check covering nothing prints like one covering everything."""
    write("docs/a.md", "# A\n")
    write("README.md", "# R\n")
    _, ok, detail = consistency.check_declared(tmp_path)
    assert not ok
    assert "matches no claim at all" in detail


def test_a_target_number_is_not_read_as_a_disk_claim(
    repo: pathlib.Path, write: Writer
) -> None:
    """Ceilings and targets are exempt, and listed to stay visible."""
    write(
        "docs/target.md",
        f"The consolidation target is {A_TARGET_NOT_A_COUNT} agents.\n",
    )
    _, ok, _ = consistency.check_declared(repo)
    assert ok
    assert A_TARGET_NOT_A_COUNT in consistency.NOT_DISK_CLAIMS


def test_an_exclusion_that_outlived_its_cause_fails(
    repo: pathlib.Path,
) -> None:
    """Ruff still skips .gemini/ after ladder step 14 deleted it."""
    _, ok, _ = consistency.check_exclusions(repo)
    assert ok, "the fixture has no .gemini/ yet"
    (repo / ".gemini" / "commands" / "one.toml").unlink()
    (repo / ".gemini" / "commands").rmdir()
    (repo / ".gemini").rmdir()
    _, ok, detail = consistency.check_exclusions(repo)
    assert not ok
    assert "Remove the exclusion" in detail


def test_an_exclusion_removed_with_its_cause_passes(
    repo: pathlib.Path, write: Writer
) -> None:
    """Dropping both the directory and the rule is the clean end."""
    write("pyproject.toml", "[tool.ruff]\nextend-exclude = []\n")
    _, ok, detail = consistency.check_exclusions(repo)
    assert ok
    assert "excluded=False" in detail


def test_the_real_repository_is_semantically_consistent(
    real_repo: pathlib.Path,
) -> None:
    """The checks run against the surface they were written to guard."""
    failed = [
        (name, detail)
        for name, ok, detail in consistency.run(real_repo)
        if not ok
    ]
    assert not failed
