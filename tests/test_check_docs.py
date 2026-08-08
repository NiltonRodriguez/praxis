"""Behaviour of ``tools/check-docs.py``.

Two kinds of test. Most build a repository containing exactly one
defect and assert the corresponding check names it -- a check nobody
has seen fail is a check nobody has seen. The last runs the whole
runner against this repository, which is the only way to know the
green it prints every day is not vacuous.

Tests that only need the throwaway repository to exist declare it with
``usefixtures`` rather than taking it as an argument they never read:
an unused parameter is indistinguishable from one somebody forgot to
use, and the distinction is what the linter is for.
"""

from __future__ import annotations

import pathlib
from collections.abc import Callable
from typing import Any

import pytest
from conftest import aim

Writer = Callable[[str, str], pathlib.Path]

#: Lines past the README budget, so a test can exceed it without
#: writing the budget itself down a second time.
OVER = 5

Capture = pytest.CaptureFixture[str]


@pytest.fixture
def repo(checks: Any, write: Writer, tmp_path: pathlib.Path) -> pathlib.Path:
    """A throwaway repository the runner is pointed at."""
    write("README.md", "# README\n")
    write("docs/a.md", "# A doc\n")
    # `main` runs the semantic checks too, and one of them reads
    # pyproject.toml to see whether an exclusion outlived its cause.
    write("pyproject.toml", "[tool.ruff]\nextend-exclude = []\n")
    aim(checks, tmp_path)
    return tmp_path


def test_a_bom_is_named_with_its_file(checks: Any, repo: pathlib.Path) -> None:
    """PowerShell writes one silently; nothing else announces it."""
    (repo / "docs" / "bom.md").write_bytes(b"\xef\xbb\xbf# Heading\n")
    checks.check_encoding()
    assert checks.failures == ["encoding: UTF-8, no BOM, no mojibake"]


@pytest.mark.usefixtures("repo")
def test_mojibake_is_named(
    checks: Any, write: Writer, capsys: Capture
) -> None:
    """UTF-8 read as latin-1 leaves a signature, not a bad file."""
    write("docs/bad.md", "# Bad\n\nprÃ¡ctica\n")
    checks.check_encoding()
    assert checks.failures
    assert "mojibake" in capsys.readouterr().out


def test_invalid_utf8_is_reported_as_a_decode_error(
    checks: Any, repo: pathlib.Path, capsys: Capture
) -> None:
    """Bytes that are not UTF-8 fail on their own terms."""
    (repo / "docs" / "raw.md").write_bytes(b"# Heading \xff\xfe\n")
    checks.check_encoding()
    assert checks.failures
    assert "not valid UTF-8" in capsys.readouterr().out


def test_clean_encoding_passes(checks: Any, repo: pathlib.Path) -> None:
    """Accented Spanish is valid text; it must not fire the check."""
    (repo / "docs" / "es.md").write_text(
        "# Práxis\n\nâ is valid in French too.\n", encoding="utf-8"
    )
    checks.check_encoding()
    assert not checks.failures


@pytest.mark.usefixtures("repo")
def test_a_broken_relative_link_is_named(
    checks: Any, write: Writer, capsys: Capture
) -> None:
    """The report names the file and the target it did not find."""
    write("docs/a.md", "# A\n\n[gone](missing.md)\n")
    checks.check_links()
    assert checks.failures
    assert "docs/a.md -> missing.md" in capsys.readouterr().out


@pytest.mark.usefixtures("repo")
def test_a_resolving_link_passes(checks: Any, write: Writer) -> None:
    """External and in-page targets are skipped, not fetched."""
    write("docs/b.md", "# B\n")
    write(
        "docs/a.md",
        "# A\n\n[b](b.md) [x](https://example.com)"
        " [top](#a) [m](mailto:a@b)\n",
    )
    checks.check_links()
    assert not checks.failures


@pytest.mark.usefixtures("repo")
def test_a_target_declared_pending_is_reported_not_failed(
    checks: Any, write: Writer, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Not-yet-written is a third state, and it stays visible."""
    monkeypatch.setattr(checks, "PENDING_TARGETS", {"later.md"})
    write("docs/a.md", "# A\n\n[later](later.md)\n")
    checks.check_links()
    assert not checks.failures
    assert checks.reports == ["links: targets pending a future deliverable"]


@pytest.mark.usefixtures("repo")
def test_a_line_range_fragment_is_rejected_outright(
    checks: Any, write: Writer, capsys: Capture
) -> None:
    """A line number is a position every edit above it moves."""
    write("docs/b.md", "# B\n")
    write("docs/a.md", "# A\n\n[b](b.md#L42-L51)\n")
    checks.check_heading_anchors()
    assert checks.failures
    assert "line anchor" in capsys.readouterr().out


@pytest.mark.usefixtures("repo")
def test_a_fragment_matching_no_heading_is_named(
    checks: Any, write: Writer, capsys: Capture
) -> None:
    """Resolving to a file and pointing at nothing inside it."""
    write("docs/b.md", "# Real heading\n")
    write("docs/a.md", "# A\n\n[b](b.md#imagined)\n")
    checks.check_heading_anchors()
    assert checks.failures
    assert "matches no heading" in capsys.readouterr().out


@pytest.mark.usefixtures("repo")
def test_a_fragment_into_a_missing_file_is_left_to_the_link_check(
    checks: Any, write: Writer
) -> None:
    """Reporting one defect twice trains readers to skim the output."""
    write("docs/a.md", "# A\n\n[gone](missing.md#anywhere)\n")
    checks.check_heading_anchors()
    assert not checks.failures


@pytest.mark.usefixtures("repo")
def test_an_in_page_anchor_resolves_against_its_own_headings(
    checks: Any, write: Writer
) -> None:
    """An empty target before the hash means "this file"."""
    write(
        "docs/a.md",
        "# A\n\n## Some **bold** heading\n\n[x](#some-bold-heading)\n",
    )
    checks.check_heading_anchors()
    assert not checks.failures


@pytest.mark.usefixtures("repo")
def test_heading_slugs_mirror_github(checks: Any, write: Writer) -> None:
    """Links collapse to text, emphasis vanishes, punctuation drops."""
    path = write(
        "docs/h.md",
        "# One · Two\n## A [link](x.md) here\n### `code` and *emphasis*\n",
    )
    slugs = checks.heading_slugs(path)
    assert "one--two" in slugs
    assert "a-link-here" in slugs
    assert "code-and-emphasis" in slugs


@pytest.mark.usefixtures("repo")
def test_the_readme_budget_is_gated(
    checks: Any, write: Writer, capsys: Capture
) -> None:
    """A README past its budget has stopped being an entry point."""
    write("README.md", "line\n" * (checks.README_MAX_LINES + OVER))
    checks.check_readme_size()
    assert checks.failures
    assert f"{checks.README_MAX_LINES + OVER} lines" in capsys.readouterr().out


@pytest.mark.usefixtures("repo")
def test_a_python_file_over_the_length_budget_is_named(
    checks: Any, write: Writer, capsys: Capture
) -> None:
    """The one gate that lives here because no linter implements it."""
    write("tools/huge.py", "x = 1\n" * (checks.PY_MAX_LINES + 1))
    checks.check_python_budget()
    assert "python: no file over 500 lines" in checks.failures
    assert "tools/huge.py" in capsys.readouterr().out


@pytest.mark.usefixtures("repo")
def test_a_python_line_over_the_width_budget_is_named(
    checks: Any, write: Writer, capsys: Capture
) -> None:
    """Duplicated from Ruff on purpose: this check always runs."""
    write("engine/wide.py", "x = '" + "y" * checks.PY_MAX_COLS + "'\n")
    checks.check_python_budget()
    assert "python: no line over 79 columns" in checks.failures
    assert "engine/wide.py:1" in capsys.readouterr().out


@pytest.mark.usefixtures("repo")
def test_python_budget_passes_on_ordinary_files(
    checks: Any, write: Writer
) -> None:
    """And reports cognitive complexity without judging it."""
    write("tools/small.py", "x = 1\n")
    checks.check_python_budget()
    assert not checks.failures
    assert checks.reports == ["python: cognitive complexity"]


def test_prose_width_ignores_the_length_of_a_link_target(
    checks: Any,
) -> None:
    """A URL cannot be wrapped, so it cannot make a line unwrapped."""
    line = "See [the design](docs/design/a-very-long-path-indeed.md) here."
    assert checks.prose_width(line) < len(line)
    assert checks.prose_width("plain text") == len("plain text")


@pytest.mark.parametrize(
    ("line", "in_fence", "expected"),
    [
        ("ordinary prose", False, True),
        ("ordinary prose", True, False),
        ("| a | table |", False, False),
        ("# A heading", False, False),
        ("    indented code", False, False),
        ("\ttabbed code", False, False),
        ("x" * 200, False, False),
    ],
)
def test_wrappable_exempts_what_cannot_be_wrapped(
    checks: Any, line: str, in_fence: bool, expected: bool
) -> None:
    """Wrapping a table, a heading or a code block changes meaning."""
    assert checks._wrappable(line, in_fence) is expected


@pytest.mark.usefixtures("repo")
def test_over_width_prose_is_named_with_its_width(
    checks: Any, write: Writer, capsys: Capture
) -> None:
    """Hard-wrapping is what keeps a sentence edit a one-line diff."""
    write("docs/wide.md", "word " * 40 + "\n")
    checks.check_markdown_style()
    assert "markdown: authored prose wraps at 100 columns" in checks.failures
    assert "docs/wide.md:1" in capsys.readouterr().out


@pytest.mark.usefixtures("repo")
def test_trailing_whitespace_is_named(
    checks: Any, write: Writer, capsys: Capture
) -> None:
    """Two invisible spaces are a Markdown hard break."""
    write("docs/ws.md", "# A\n\nsome text  \n")
    checks.check_markdown_style()
    assert any("trailing whitespace" in f for f in checks.failures)
    assert "docs/ws.md:3" in capsys.readouterr().out


@pytest.mark.usefixtures("repo")
def test_fenced_code_is_exempt_from_the_width_rule(
    checks: Any, write: Writer
) -> None:
    """Code cannot be rewrapped without changing what it does."""
    write("docs/f.md", "# A\n\n```\n" + "x" * 150 + "\n```\n")
    checks.check_markdown_style()
    assert not checks.failures


@pytest.mark.usefixtures("repo")
def test_imported_reference_material_is_not_rewrapped(
    checks: Any, write: Writer
) -> None:
    """Historically preserved documents are exempt by directory."""
    write("docs/reference/legacy.md", "word " * 40 + "\n")
    checks.check_markdown_style()
    assert not checks.failures


def test_markdown_files_skips_the_git_directory(
    checks: Any, repo: pathlib.Path, write: Writer
) -> None:
    """A packed ref or a hook template is not authored prose."""
    write(".git/objects/note.md", "# not ours\n")
    found = {p.name for p in checks.markdown_files(repo)}
    assert "note.md" not in found


def test_gate_prints_pass_and_fail_distinctly(
    checks: Any, capsys: Capture
) -> None:
    """A check never disappears from the output, whatever it found."""
    checks.gate("a passing thing", ok=True)
    checks.gate("a failing thing", ok=False, detail="because")
    out = capsys.readouterr().out
    assert "pass  a passing thing" in out
    assert "FAIL  a failing thing" in out
    assert "because" in out
    assert checks.failures == ["a failing thing"]


def test_report_shows_a_measurement_without_judging_it(
    checks: Any, capsys: Capture
) -> None:
    """The third gate state: measured, shown, not binding."""
    checks.report("a measurement", "42, and no threshold is configured")
    assert "report  a measurement" in capsys.readouterr().out
    assert not checks.failures
    assert checks.reports == ["a measurement"]


@pytest.mark.usefixtures("repo")
def test_a_register_not_written_yet_is_reported_not_failed(
    checks: Any, write: Writer, capsys: Capture
) -> None:
    """An index not written is not an index that is wrong."""
    write(
        "docs/design.md",
        "# D\n\n## Decisions\n\n"
        "### D-0001 · A title — accepted · 2026-08-07\n\n"
        "**Context** — a context long enough to count.\n"
        "**Decision** — a decision long enough to count.\n"
        "**Rejected** — the alternative weighed and dropped.\n"
        "**Consequences** — what this costs us later on.\n",
    )
    checks.main()
    assert "not written yet" in capsys.readouterr().out
    assert "decisions: index cross-check" in checks.reports


def test_the_runner_passes_on_this_repository(
    checks: Any, capsys: Capture
) -> None:
    """The green printed every day, asserted rather than trusted.

    Running `main` end to end is what makes the rest of this file
    meaningful: each test above proves a check can fail, and this one
    proves that on the real surface none of them does.
    """
    assert checks.main() == 0
    out = capsys.readouterr().out
    assert "0 failing" in out
    assert "FAIL" not in out
