#!/usr/bin/env python3
"""Self-consistency checks for the PRAXIS documentation and scripts.

Standalone on purpose. This is the seed of ``engine doctor`` (roadmap
step 6): when the engine package exists these checks move into
``engine/doctor.py`` and this file is removed. It lives in ``tools/``
rather than ``engine/`` so as not to imply a half-built engine package.

Every defect it catches was a defect actually present in the repository
at some point, found by reading. Reading does not scale or repeat.

Checks mirror the three gate states the framework defines in
``docs/design/guardrails.md`` — a check never disappears from output:

* ``pass`` / ``fail`` — binding.
* ``report`` — measured and shown, not judged.

The runner. Two companions hold the checks this file has no room for:
``register.py`` (the decision register) and ``consistency.py`` (stated
values against reality). Both return results rather than printing, so
this stays the only place that decides what a result means.

One gate lives here because no linter enforces it: Python file length.
Ruff owns everything else, and ``complexipy`` owns cognitive
complexity; see ``pyproject.toml``.

Example:
    $ python tools/check-docs.py
    $ echo $?   # 0 when nothing failed

No third-party dependencies. Python 3.12+.
"""

from __future__ import annotations

import pathlib
import re
import sys

import consistency
import register

ROOT = pathlib.Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
PRAXIS = ROOT / "core"
#: The benchmark that decides whether the MVP is accepted (D-0044).
#: In scope from the day the directory was created, not from the day
#: someone notices it drifted: the recorded lesson is that a check's
#: reach ages with the repository, and the fix is to widen it when the
#: surface appears rather than after it rots.
BENCHMARK = ROOT / "benchmark"

#: Link targets not yet written. Reported, never hidden. Remove an
#: entry the moment its file lands.
PENDING_TARGETS: set[str] = set()

#: Sequences that only occur when UTF-8 is decoded as latin-1, plus the
#: replacement character. Deliberately not single accented letters: a
#: bare "â" is valid in French, Portuguese and in *prâxis* itself, and
#: a check that fires on legitimate text is a check people switch off.
MOJIBAKE = (
    "Ã©",  # Ã© — é
    "Ã¡",  # Ã¡ — á
    "Ã­",  # Ã­ — í
    "Ã³",  # Ã³ — ó
    "Ãº",  # Ãº — ú
    "Ã±",  # Ã± — ñ
    "Ã¢",  # Ã¢ — â
    "â",  # â€ — the dash and curly-quote family
    # "Â" followed by NBSP, written escaped on purpose: the
    # NBSP is invisible, and this tuple is read by people asking
    # what the detector fires on.
    "\xc2\xa0",
    "ï»¿",  # ï»¿ — BOM decoded as text
    "�",  # replacement character
)

LINK = re.compile(r"\[[^\]]+\]\(([^)\s]+)\)")

#: A line-range fragment, rejected outright (D-0058). It names a
#: position that every edit above it moves, and nothing announces the
#: drift: both that existed here were wrong, and one of them was wrong
#: only because its target had been rewritten since.
LINE_ANCHOR = re.compile(r"^L\d+(?:-L?\d+)?$", re.IGNORECASE)
#: GitHub's heading slugger, in three substitutions: inline links
#: collapse to their text, emphasis and code ticks vanish, and anything
#: that is not a word character, hyphen or space is dropped before
#: spaces become hyphens.
SLUG_LINK = re.compile(r"\[([^\]]*)\]\([^)]*\)")
SLUG_MARKUP = re.compile(r"[*_`~]")
SLUG_DROP = re.compile(r"[^\w\- ]", re.UNICODE)

README_MAX_LINES = 200
PY_MAX_LINES = 500
PY_MAX_COLS = 79

#: Authored Markdown hard-wraps at this width so that changing a
#: sentence produces a one-line diff instead of "the whole paragraph
#: changed". Tables, fenced code and bare links are exempt: they cannot
#: be wrapped without changing what they mean.
MD_MAX_COLS = 100
#: Imported, historically preserved material. Not rewrapped.
MD_EXEMPT_DIRS = ("reference",)

failures: list[str] = []
reports: list[str] = []


def gate(name: str, ok: bool, detail: str = "") -> None:
    """Record and print a binding pass/fail check.

    Args:
        name: What was checked, phrased as the passing condition.
        ok: Whether it passed.
        detail: Evidence, shown on its own indented line.
    """
    tail = f"\n        {detail}" if detail else ""
    print(f"{'pass' if ok else 'FAIL':>6}  {name}{tail}")
    if not ok:
        failures.append(name)


def report(name: str, detail: str) -> None:
    """Print a measured value without passing or failing it.

    See ``docs/design/guardrails.md`` on the three gate states: a
    threshold nobody configured is reported, never invented.

    Args:
        name: What was measured.
        detail: The measurement and why it is not binding.
    """
    print(f"{'report':>6}  {name}\n        {detail}")
    reports.append(name)


def markdown_files(base: pathlib.Path) -> list[pathlib.Path]:
    """Return every Markdown file under ``base``, sorted.

    Args:
        base: Directory to walk.

    Returns:
        Sorted paths, excluding anything inside ``.git``.
    """
    return sorted(p for p in base.rglob("*.md") if ".git" not in p.parts)


def python_files() -> list[pathlib.Path]:
    """Return the framework's own Python sources, sorted.

    Returns:
        Sorted paths under ``tools/``, ``engine/`` and ``benchmark/``.
    """
    found: list[pathlib.Path] = []
    for folder in ("tools", "engine", "benchmark"):
        base = ROOT / folder
        if base.is_dir():
            found += list(base.rglob("*.py"))
    return sorted(found)


def check_encoding() -> None:
    """Fail if any Markdown file has a BOM, bad UTF-8 or mojibake.

    PowerShell 5.1 silently destroys non-cp1252 characters on a
    read-write round trip. This check is why that was caught.
    """
    bad = []
    for path in markdown_files(ROOT):
        raw = path.read_bytes()
        rel = path.relative_to(ROOT).as_posix()
        if raw[:3] == b"\xef\xbb\xbf":
            bad.append(f"{rel}: UTF-8 BOM")
            continue
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError as exc:
            bad.append(f"{rel}: not valid UTF-8 ({exc.reason})")
            continue
        bad += [f"{rel}: mojibake {m!r}" for m in MOJIBAKE if m in text]
    gate(
        "encoding: UTF-8, no BOM, no mojibake",
        not bad,
        "; ".join(bad[:5]),
    )


def check_links() -> None:
    """Gate that every relative Markdown link resolves.

    ``docs/`` and ``core/`` link into each other; checking one
    alone misses half of them. ``benchmark/`` links into both.
    """
    broken: list[str] = []
    pending: list[str] = []
    bases = [
        *markdown_files(DOCS),
        *markdown_files(PRAXIS),
        *markdown_files(BENCHMARK),
    ]
    for path in bases:
        for match in LINK.finditer(path.read_text(encoding="utf-8")):
            target = match.group(1)
            # Scheme prefixes are skipped, not requested. Nothing
            # here opens a connection.
            if target.startswith(("http", "#", "mailto:")):
                continue
            relative = target.split("#")[0]
            if (path.parent / relative).exists():
                continue
            rel = path.relative_to(ROOT).as_posix()
            entry = f"{rel} -> {target}"
            name = pathlib.PurePosixPath(relative).name
            bucket = pending if name in PENDING_TARGETS else broken
            bucket.append(entry)

    gate("links: relative links resolve", not broken, "; ".join(broken))
    if pending:
        report(
            "links: targets pending a future deliverable",
            f"{len(pending)} link(s) to {sorted(PENDING_TARGETS)}",
        )


def heading_slugs(path: pathlib.Path) -> set[str]:
    """Return the anchor slugs of a Markdown file's ATX headings.

    Mirrors GitHub: collapse inline links to their text, strip
    emphasis, lowercase, drop punctuation, spaces to hyphens.

    Two ways this set comes out wider than GitHub's, both chosen
    deliberately. Duplicate headings, which GitHub suffixes ``-1``,
    collapse onto the base slug; and a ``#`` comment inside a fence is
    read as a heading. Both make the check accept an anchor GitHub
    might not, never reject one it would resolve. That direction is the
    point: a detector that fires on valid input is a detector someone
    switches off.

    Args:
        path: Markdown file to read.

    Returns:
        Every anchor the file is taken to expose.
    """
    slugs: set[str] = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.startswith("#"):
            continue
        text = SLUG_LINK.sub(r"\1", line.lstrip("#").strip())
        text = SLUG_MARKUP.sub("", text).lower()
        slugs.add(SLUG_DROP.sub("", text).replace(" ", "-"))
    return slugs


def _anchor_defect(
    path: pathlib.Path, rel: str, relative: str, fragment: str
) -> list[str]:
    """Judge one link fragment.

    Args:
        path: The file holding the link.
        rel: Its repository-relative path, for the message.
        relative: The link target with the fragment removed; empty
            for an in-page anchor.
        fragment: The fragment, without its ``#``.

    Returns:
        At most one message. A missing target file yields nothing:
        ``check_links`` owns that case and reporting it twice trains
        readers to skim the output.
    """
    if LINE_ANCHOR.match(fragment):
        return [f"{rel} -> #{fragment} is a line anchor (D-0058)"]
    target = (path.parent / relative) if relative else path
    if not target.is_file():
        return []
    if fragment.lower() not in heading_slugs(target):
        return [f"{rel} -> {relative}#{fragment} matches no heading"]
    return []


def check_heading_anchors() -> None:
    """Gate every link fragment against the target's headings.

    ``check_links`` splits the fragment off and never looks at it, so
    a citation may resolve to a file and point at nothing inside it.
    That is not an oversight in that check: it is a surface a
    ``split("#")[0]`` silently excused, and both fragments in the
    repository were wrong when this was written. See D-0058.
    """
    bad: list[str] = []
    bases = [
        *markdown_files(DOCS),
        *markdown_files(PRAXIS),
        *markdown_files(BENCHMARK),
    ]
    for path in bases:
        rel = path.relative_to(ROOT).as_posix()
        for match in LINK.finditer(path.read_text(encoding="utf-8")):
            target = match.group(1)
            if target.startswith(("http", "mailto:")) or "#" not in target:
                continue
            relative, _, fragment = target.partition("#")
            bad += _anchor_defect(path, rel, relative, fragment)
    gate(
        "links: fragments resolve to a heading, never a line",
        not bad,
        "; ".join(bad[:6]),
    )


def check_readme_size() -> None:
    """Gate the README against its declared line budget."""
    lines = (ROOT / "README.md").read_text(encoding="utf-8")
    count = len(lines.splitlines())
    gate(
        f"README.md is at most {README_MAX_LINES} lines",
        count <= README_MAX_LINES,
        f"{count} lines",
    )


def check_python_budget() -> None:
    """Gate Python file length and line width.

    Ruff owns every other Python rule. It has no file-length rule, so
    the 500-line maintainability limit is enforced here. Line width is
    duplicated from Ruff deliberately: Ruff is not installed in every
    environment and this check always runs.
    """
    long_files = []
    wide_lines = []
    for path in python_files():
        rel = path.relative_to(ROOT).as_posix()
        lines = path.read_text(encoding="utf-8").splitlines()
        if len(lines) > PY_MAX_LINES:
            long_files.append(f"{rel}: {len(lines)} lines")
        wide_lines += [
            f"{rel}:{i}"
            for i, line in enumerate(lines, 1)
            if len(line) > PY_MAX_COLS
        ]
    gate(
        f"python: no file over {PY_MAX_LINES} lines",
        not long_files,
        "; ".join(long_files),
    )
    gate(
        f"python: no line over {PY_MAX_COLS} columns",
        not wide_lines,
        "; ".join(wide_lines[:6]),
    )
    report(
        "python: cognitive complexity",
        "binding, but owned by pyproject.toml, not here — "
        "`uv run complexipy --max-complexity-allowed 15 tools engine`",
    )


LINK_TARGET = re.compile(r"\]\([^)]*\)")


def prose_width(line: str) -> int:
    """Return the line's width counting prose, not link syntax.

    A URL cannot be broken across lines, so a paragraph pushed over
    the limit by a long path is not an unwrapped paragraph. Collapsing
    link targets measures what an author can actually control.

    Args:
        line: The raw source line.

    Returns:
        Length with every ``](target)`` collapsed to two characters.
    """
    return len(LINK_TARGET.sub("]()", line))


def _wrappable(line: str, in_fence: bool) -> bool:
    """Whether a Markdown line is expected to obey the width limit.

    Args:
        line: The raw source line.
        in_fence: Whether it sits inside a fenced code block.

    Returns:
        False for content that cannot be wrapped without changing
        meaning: code, tables, headings, and single long tokens.
    """
    if in_fence:
        return False
    # Indentation is read on the raw line. `lstrip()` removes exactly
    # the four spaces or the tab that make a block a code block, so
    # testing the stripped line could never match either prefix: both
    # were dead from the day they were written, and the first indented
    # block over the limit would have been flagged as unwrapped prose.
    if line.startswith(("    ", "\t")):
        return False
    # A heading cannot be wrapped without becoming two headings.
    if line.lstrip().startswith(("|", "#")):
        return False
    longest_token = max((len(t) for t in line.split()), default=0)
    return longest_token <= MD_MAX_COLS


def _scan_style(
    path: pathlib.Path, wide: list[str], trailing: list[str]
) -> None:
    """Collect width and whitespace defects from one file.

    Args:
        path: The Markdown file to read.
        wide: Collects over-width prose locations, mutated.
        trailing: Collects trailing-whitespace locations, mutated.
    """
    rel = path.relative_to(ROOT).as_posix()
    in_fence = False
    for i, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
            continue
        if line != line.rstrip():
            trailing.append(f"{rel}:{i}")
        width = prose_width(line)
        if width > MD_MAX_COLS and _wrappable(line, in_fence):
            wide.append(f"{rel}:{i} ({width})")


def check_markdown_style() -> None:
    """Gate Markdown width and trailing whitespace.

    Trailing whitespace matters beyond tidiness: two spaces before a
    newline is a Markdown hard break, so an invisible character
    changes how a paragraph renders.
    """
    wide: list[str] = []
    trailing: list[str] = []
    authored = [
        *markdown_files(DOCS),
        *markdown_files(BENCHMARK),
        ROOT / "README.md",
    ]
    for path in authored:
        if not any(part in MD_EXEMPT_DIRS for part in path.parts):
            _scan_style(path, wide, trailing)
    gate(
        f"markdown: authored prose wraps at {MD_MAX_COLS} columns",
        not wide,
        "; ".join(wide[:6]),
    )
    gate(
        "markdown: no trailing whitespace (it is a hard line break)",
        not trailing,
        "; ".join(trailing[:6]),
    )


def main() -> int:
    """Run every check and summarise.

    Returns:
        1 if any binding check failed, otherwise 0.
    """
    print(f"PRAXIS self-consistency checks — {ROOT}\n")
    check_encoding()
    found, results = register.collect(markdown_files(DOCS), ROOT)
    index = register.check_index(DOCS, found)
    if index is None:
        report(
            "decisions: index cross-check",
            f"docs/{register.REGISTER} not written yet — "
            f"{len(found)} entries would need indexing",
        )
    else:
        results.append(index)
    for name, ok, detail in results:
        gate(name, ok, detail)
    check_links()
    check_heading_anchors()
    check_readme_size()
    check_markdown_style()
    check_python_budget()
    for name, ok, detail in consistency.run(ROOT):
        gate(name, ok, detail)

    print()
    for number, (where, title, state, successor, _) in found.items():
        loc = where.replace("docs/", "")
        mark = f"{state} by {successor}" if successor else state
        print(f"        {number}  {mark:10} {loc:30} {title[:44]}")

    print(f"\n{len(failures)} failing, {len(reports)} reported.")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
