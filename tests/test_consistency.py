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
import rules

Writer = Callable[[str, str], pathlib.Path]

#: Checks `run` reports, one per entry in its return list.
SEMANTIC_CHECKS = 5
#: A value in NOT_DISK_CLAIMS, used to show the exemption is real.
A_TARGET_NOT_A_COUNT = 12

#: Counts that make every DECLARED pattern resolve against disk. One
#: of each thing named, plus the whitelisted documents the fixture is
#: obliged to carry: two of them are agents or workflows, and the
#: counts are stated rather than derived so that a change to
#: STATUS_WRITERS fails a test instead of quietly rewriting the claim.
TRUE_CLAIMS = """
The suite ships 1 TOML commands, 2 agents, 3 workflows,
1 templates and 1 governance files.
"""


@pytest.fixture
def repo(write: Writer, tmp_path: pathlib.Path) -> pathlib.Path:
    """A minimal repository that every consistency check passes.

    It has to contain every document on the status-writer whitelist,
    now that a listed document which stops instructing is a failure.
    That is the point of the symmetry rather than a cost of it: the
    list is a record of debt, and a repository where the debt is
    already gone should not be describable as one that passes with the
    debt still listed.
    """
    write(".gemini/commands/one.toml", "prompt = 'x'\n")
    write("core/agents/one.md", "# Agent\n")
    write("core/workflows/one.md", "# Workflow\n")
    write("core/templates/one.md", "# Template\n")
    write("core/governance/one.md", "# Governance\n")
    for name, _ in rules.STATUS_WRITERS:
        write(f"core/{name}", f"Update `{rules.STATUS_FILE}` when done.\n")
    write("docs/mvp.md", f"# MVP\n{TRUE_CLAIMS}\n_praxis/ moved.\n")
    write("docs/design/harness-adapters.md", "# H\n_praxis/ moved.\n")
    write("docs/design/deterministic-engine.md", "# E\n_praxis/ moved.\n")
    write("README.md", "# README\n")
    write("pyproject.toml", '[tool.ruff]\nextend-exclude = [".gemini"]\n')
    return tmp_path


def test_a_clean_repository_passes_every_check(
    repo: pathlib.Path,
) -> None:
    """Every check agrees on a repository built to be consistent."""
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
    """A number right once and now right about nothing.

    The disk figure is the fixture's, stated as a literal for the same
    reason TRUE_CLAIMS is: reporting the wrong number is the whole
    behaviour under test, so recomputing it here would assert the
    check against a copy of itself.
    """
    write("docs/stale.md", "The suite ships 7 agents.\n")
    _, ok, detail = consistency.check_declared(repo)
    assert not ok
    assert "states 7" in detail
    assert "core/agents=2" in detail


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
    assert A_TARGET_NOT_A_COUNT in rules.NOT_DISK_CLAIMS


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


@pytest.mark.parametrize(
    ("line", "instructs"),
    [
        ("Write it to `_praxis-output/status.yaml`.", True),
        ("- Update `_praxis-output/status.yaml`:", True),
        ("- **Write**: `.gemini/context/`, `status.yaml`", True),
        ("After the workflow, update `status.yaml`:", True),
        # The target form. Every remaining instruction is being
        # rewritten into one of these two shapes.
        ("Engine writes verdict block to `status.yaml`.", False),
        ("The State Engine -- not this agent -- writes to status.yaml", False),
        ("an agent never hand-edits `gates.*` in `status.yaml`", False),
        # A checklist condition, not a command: English puts the verb
        # after its object when asserting state.
        ("- [ ] `_praxis-output/status.yaml` updated", False),
        # An input list.
        ("- `_praxis-output/status.yaml` -- gate metrics", False),
        # The anchor that documents the format, not an order to apply
        # it. `\b` alone treated the hyphens as word boundaries and
        # read `update` out of the identifier -- the check's first run
        # against the real repository found this and nothing else.
        ("- `helpers.md#status-update-protocol` -- status.yaml format", False),
    ],
)
def test_an_instruction_is_told_apart_from_a_description(
    line: str, instructs: bool
) -> None:
    """Two conditions: verb before the file, and no writer named."""
    assert consistency.instructs_write(line) is instructs


def test_a_document_outside_the_list_that_instructs_the_write_fails(
    repo: pathlib.Path, write: Writer
) -> None:
    """The ratchet: a new file fails by name, not by count."""
    write("core/governance/new.md", "Update `status.yaml` when done.\n")
    _, ok, detail = consistency.check_status_writers(repo)
    assert not ok
    assert "core/governance/new.md:1" in detail


def test_a_listed_document_may_still_instruct_the_write(
    repo: pathlib.Path, write: Writer
) -> None:
    """The list is what shrinks; the instruction inside it is debt."""
    write("core/helpers.md", "Update `status.yaml` after the workflow.\n")
    _, ok, _ = consistency.check_status_writers(repo)
    assert ok


def test_a_listed_document_that_stopped_instructing_fails(
    repo: pathlib.Path, write: Writer
) -> None:
    """The half a whitelist usually lacks, and the one that shrinks it.

    `classify.md` was corrected and taken off the list by hand, in the
    same step that created it. Nothing would have noticed if the second
    half had not happened, and an entry that permits a write nobody
    makes is how a ratchet stops being a record of debt.
    """
    write("core/helpers.md", "The Engine -- not this agent -- writes it.\n")
    _, ok, detail = consistency.check_status_writers(repo)
    assert not ok
    assert "helpers.md no longer instructs the write" in detail


def test_a_listed_document_deleted_outright_fails_the_same_way(
    repo: pathlib.Path,
) -> None:
    """Gone and corrected are one case: the entry has to come off."""
    (repo / "core" / "helpers.md").unlink()
    _, ok, detail = consistency.check_status_writers(repo)
    assert not ok
    assert "helpers.md no longer instructs the write" in detail


def test_the_clean_detail_names_the_documents_still_on_the_list(
    repo: pathlib.Path,
) -> None:
    """A passing ratchet must show what it is still permitting.

    A budget prints a number, and a number that never moves looks the
    same as one nobody has to move. Printing the filenames is what
    makes an unshrinking list visible at a glance.
    """
    _, ok, detail = consistency.check_status_writers(repo)
    assert ok
    assert "helpers.md" in detail
    assert "project-setup.md" in detail
    # classify.md came off the list in the step that installed it.
    assert "classify.md" not in detail
