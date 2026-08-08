"""Behaviour of ``tools/register.py``.

The register's whole value is that entries are appended and never
edited, so the invariants worth testing are the ones that catch an
edit: a number defined twice, a hole where an entry was removed, a
mandatory field hollowed out, an index that drifted from disk.
"""

from __future__ import annotations

import pathlib
from collections.abc import Callable

import pytest
import register

Writer = Callable[[str, str], pathlib.Path]

#: Decisions on disk when this test was written. A floor, not a count:
#: the current number lives in docs/decisions.md, and restating it here
#: would be the drift the register exists to catch.
DECISIONS_AT_STEP_THREE = 62

FIELDS = (
    "**Context** — a context long enough to count as written.\n"
    "**Decision** — a decision long enough to count as written.\n"
    "**Rejected** — the alternative that was weighed and dropped.\n"
    "**Consequences** — what this costs us later, spelled out.\n"
)


def entry(
    number: str,
    title: str = "A decision with a title",
    state: str = "accepted",
    body: str = FIELDS,
) -> str:
    """Render one entry the way ``decisions.md`` writes them."""
    return f"### {number} · {title} — {state} · 2026-08-07\n\n{body}\n"


def find(
    paths: list[pathlib.Path], root: pathlib.Path, name: str
) -> tuple[str, bool, str]:
    """Run ``collect`` and return the one result whose name contains."""
    _, results = register.collect(paths, root)
    matches = [r for r in results if name in r[0]]
    assert matches, [r[0] for r in results]
    return matches[0]


@pytest.fixture
def docs(write: Writer, tmp_path: pathlib.Path) -> pathlib.Path:
    """A ``docs/`` directory holding a two-entry register."""
    write(
        "docs/decisions.md",
        "# Decisions\n\n"
        "| ID | Title |\n|---|---|\n"
        "| [D-0001](#d-0001) | one |\n"
        "| [D-0002](#d-0002) | two |\n\n" + entry("D-0001") + entry("D-0002"),
    )
    return tmp_path / "docs"


def test_a_well_formed_register_passes_every_invariant(
    docs: pathlib.Path,
) -> None:
    """Two entries, indexed, no gaps, nothing superseded."""
    paths = [docs / "decisions.md"]
    found, results = register.collect(paths, docs.parent)
    assert set(found) == {"D-0001", "D-0002"}
    assert all(ok for _, ok, _ in results), results
    index = register.check_index(docs, found)
    assert index is not None
    assert index[1], index[2]


def test_the_register_file_is_scanned_whole(write: Writer) -> None:
    """Its entries live outside a `## Decisions` section."""
    path = write("decisions.md", "# D\n" + entry("D-0001"))
    body = register.decision_body(path, path.read_text(encoding="utf-8"))
    assert body is not None
    assert "D-0001" in body


def test_a_design_document_is_scanned_below_its_decisions_heading(
    write: Writer,
) -> None:
    """Prose above the heading cannot define a decision by accident."""
    text = "# Design\n\nA draft of D-9999 above.\n\n## Decisions\n\n" + entry(
        "D-0007"
    )
    path = write("design.md", text)
    body = register.decision_body(path, text)
    assert body is not None
    assert "D-9999" not in body
    assert "D-0007" in body


def test_a_document_with_no_decisions_section_is_skipped(
    write: Writer,
) -> None:
    """None is how the caller knows there is nothing to read."""
    path = write("readme.md", "# Read me\n\nNo decisions here.\n")
    text = path.read_text(encoding="utf-8")
    assert register.decision_body(path, text) is None


def test_entries_run_to_the_next_header_and_the_last_to_the_end() -> None:
    """The boundary arithmetic is the part that is subtly wrong."""
    body = entry("D-0001", body="**Context** — first entry body.\n") + entry(
        "D-0002", body="**Context** — second entry body.\n"
    )
    parsed = register.entries_in(body)
    assert [p[0] for p in parsed] == ["D-0001", "D-0002"]
    assert "first entry body" in parsed[0][3]
    assert "second entry body" not in parsed[0][3]
    assert "second entry body" in parsed[1][3]


def test_a_missing_mandatory_field_is_named() -> None:
    """Four fields are required; the report says which one is absent."""
    hollowed = FIELDS.replace("**Rejected**", "**Other**")
    assert register.empty_fields(hollowed) == ["**Rejected**"]


def test_a_token_gesture_counts_as_empty() -> None:
    """`N/A` in a costume is still `N/A`."""
    assert "**Rejected**" in register.empty_fields(
        FIELDS.replace(
            "**Rejected** — the alternative that was weighed and dropped.",
            "**Rejected** — none",
        )
    )


def test_a_hollow_field_fails_the_check(
    docs: pathlib.Path, write: Writer
) -> None:
    """The failure names the decision and the field together."""
    write(
        "docs/decisions.md",
        entry("D-0001", body="**Context** — only this one is written.\n"),
    )
    _, ok, detail = find([docs / "decisions.md"], docs.parent, "four fields")
    assert not ok
    assert "D-0001" in detail
    assert "**Decision**" in detail


def test_the_same_number_in_two_documents_fails(
    docs: pathlib.Path, write: Writer
) -> None:
    """A duplicate names both files: either could be the wrong one."""
    write("docs/design.md", "# Design\n\n## Decisions\n\n" + entry("D-0001"))
    _, ok, detail = find(
        sorted((docs).glob("*.md")), docs.parent, "no duplicate"
    )
    assert not ok
    assert "design.md" in detail
    assert "decisions.md" in detail


def test_a_hole_in_the_numbering_is_named(
    docs: pathlib.Path, write: Writer
) -> None:
    """A gap means an entry was deleted, which the register forbids."""
    write("docs/decisions.md", entry("D-0001") + entry("D-0003"))
    _, ok, detail = find([docs / "decisions.md"], docs.parent, "no gaps")
    assert not ok
    assert "D-0002" in detail


def test_an_empty_register_reports_no_gap_result(
    write: Writer, tmp_path: pathlib.Path
) -> None:
    """Nothing written is a different state from something missing."""
    write("docs/decisions.md", "# Decisions\n")
    _, results = register.collect([tmp_path / "docs/decisions.md"], tmp_path)
    assert not any("no gaps" in name for name, _, _ in results)


def test_superseded_without_a_pointer_fails(
    docs: pathlib.Path, write: Writer
) -> None:
    """The state was prose in the register whose value is not."""
    write("docs/decisions.md", entry("D-0001", state="superseded"))
    _, ok, detail = find([docs / "decisions.md"], docs.parent, "successor")
    assert not ok
    assert "no successor named" in detail


def test_superseded_by_a_number_never_written_fails(
    docs: pathlib.Path, write: Writer
) -> None:
    """A pointer at nothing passes every structural check there is."""
    write(
        "docs/decisions.md",
        entry(
            "D-0001",
            state="superseded",
            body=FIELDS + "\nsuperseded by D-0099\n",
        ),
    )
    _, ok, detail = find([docs / "decisions.md"], docs.parent, "successor")
    assert not ok
    assert "D-0099 does not exist" in detail


def test_a_decision_cannot_supersede_itself(
    docs: pathlib.Path, write: Writer
) -> None:
    """Self-reference resolves and still records nothing."""
    write(
        "docs/decisions.md",
        entry(
            "D-0001",
            state="superseded",
            body=FIELDS + "\nsuperseded by D-0001\n",
        ),
    )
    _, ok, detail = find([docs / "decisions.md"], docs.parent, "successor")
    assert not ok
    assert "supersedes itself" in detail


def test_a_valid_supersede_pointer_passes(
    docs: pathlib.Path, write: Writer
) -> None:
    """The lifecycle the register publishes, actually followed."""
    write(
        "docs/decisions.md",
        entry(
            "D-0001",
            state="superseded",
            body=FIELDS + "\nsuperseded by D-0002\n",
        )
        + entry("D-0002"),
    )
    found, _ = register.collect([docs / "decisions.md"], docs.parent)
    assert found["D-0001"][3] == "D-0002"
    _, ok, _ = find([docs / "decisions.md"], docs.parent, "successor")
    assert ok


def test_an_index_row_missing_its_entry_fails(
    docs: pathlib.Path, write: Writer
) -> None:
    """A ghost row indexes a decision that was never written."""
    write(
        "docs/decisions.md",
        "| [D-0001](#a) | one |\n| [D-0002](#b) | two |\n\n" + entry("D-0001"),
    )
    found, _ = register.collect([docs / "decisions.md"], docs.parent)
    result = register.check_index(docs, found)
    assert result is not None
    assert not result[1]
    assert "ghosts: ['D-0002']" in result[2]


def test_an_entry_missing_from_the_index_fails(
    docs: pathlib.Path, write: Writer
) -> None:
    """Written but unindexed is the drift the cross-check exists for."""
    write("docs/decisions.md", entry("D-0001") + entry("D-0002"))
    found, _ = register.collect([docs / "decisions.md"], docs.parent)
    result = register.check_index(docs, found)
    assert result is not None
    assert not result[1]
    assert "not indexed" in result[2]


def test_no_register_file_yet_is_not_a_failure(
    tmp_path: pathlib.Path,
) -> None:
    """An index not written is a different state from a wrong one."""
    (tmp_path / "docs").mkdir()
    assert register.check_index(tmp_path / "docs", {}) is None


def test_the_real_register_holds_its_invariants(
    real_repo: pathlib.Path,
) -> None:
    """The checks run against the register they were written for."""
    docs = real_repo / "docs"
    paths = sorted(p for p in docs.rglob("*.md") if ".git" not in p.parts)
    found, results = register.collect(paths, real_repo)
    index = register.check_index(docs, found)
    assert index is not None
    assert [r for r in [*results, index] if not r[1]] == []
    assert len(found) >= DECISIONS_AT_STEP_THREE


IN_PART = (
    "\n**Superseded in part** — the second clause only;"
    " superseded by D-0002.\n"
)


def test_a_partial_supersede_that_names_its_clause_passes(
    docs: pathlib.Path, write: Writer
) -> None:
    """One clause dies, the rest holds, and both are legible."""
    write(
        "docs/decisions.md",
        "| [D-0001](#a) |\n| [D-0002](#b) |\n\n"
        + entry(
            "D-0001",
            state="partially-superseded",
            body=FIELDS + IN_PART,
        )
        + entry("D-0002"),
    )
    _, ok, detail = find([docs / "decisions.md"], docs.parent, "revised")
    assert ok, detail


def test_a_partial_supersede_without_its_clause_fails(
    docs: pathlib.Path, write: Writer
) -> None:
    """A partial mark with no named clause is a hedge, not a state."""
    write(
        "docs/decisions.md",
        entry(
            "D-0001",
            state="partially-superseded",
            body=FIELDS + "\nsuperseded by D-0002\n",
        )
        + entry("D-0002"),
    )
    _, ok, detail = find([docs / "decisions.md"], docs.parent, "revised")
    assert not ok
    assert "no **Superseded in part** clause" in detail


def test_a_partial_supersede_without_a_pointer_fails(
    docs: pathlib.Path, write: Writer
) -> None:
    """The successor requirement covers the new state too."""
    write(
        "docs/decisions.md",
        entry(
            "D-0001",
            state="partially-superseded",
            body=FIELDS + "\n**Superseded in part** — the second clause.\n",
        ),
    )
    _, ok, detail = find([docs / "decisions.md"], docs.parent, "revised")
    assert not ok
    assert "partially-superseded, no successor named" in detail
