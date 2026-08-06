#!/usr/bin/env python3
"""Self-consistency checks for the PRAXIS documentation and scripts.

Standalone on purpose. This is the seed of ``engine doctor`` (roadmap
step 12): when the engine package exists these checks move into
``engine/doctor.py`` and this file is removed. It lives in ``tools/``
rather than ``engine/`` so as not to imply a half-built engine package.

Every defect it catches was a defect actually present in the repository
at some point, found by reading. Reading does not scale or repeat.

Checks mirror the three gate states the framework defines in
``docs/design/guardrails.md`` — a check never disappears from output:

* ``pass`` / ``fail`` — binding.
* ``report`` — measured and shown, not judged.

Two gates here exist because no linter enforces them: Python file
length and cognitive complexity. Ruff owns everything else; see
``pyproject.toml``.

Example:
    $ python tools/check-docs.py
    $ echo $?   # 0 when nothing failed

No third-party dependencies. Python 3.9+.
"""

from __future__ import annotations

import collections
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
PRAXIS = ROOT / "_praxis"
REGISTER = "decisions.md"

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
    "Â ",  # Â  — non-breaking space artifact
    "ï»¿",  # ï»¿ — BOM decoded as text
    "�",  # replacement character
)

DECISION_HEADER = re.compile(
    r"^### (D-\d{4}) · (.+?) — (accepted|proposed|superseded)"
    r" · (\d{4}-\d{2}-\d{2})\s*$",
    re.M,
)
DECISION_FIELDS = (
    "**Context**",
    "**Decision**",
    "**Rejected**",
    "**Consequences**",
)
#: A field shorter than this is "N/A" wearing a costume.
MIN_FIELD_CHARS = 20
LINK = re.compile(r"\[[^\]]+\]\(([^)\s]+)\)")
INDEX_ROW = re.compile(r"^\| \[?(D-\d{4})", re.M)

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
    return sorted(
        p for p in base.rglob("*.md") if ".git" not in p.parts
    )


def python_files() -> list[pathlib.Path]:
    """Return the framework's own Python sources, sorted.

    Returns:
        Sorted paths under ``tools/`` and ``engine/``.
    """
    found: list[pathlib.Path] = []
    for folder in ("tools", "engine"):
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


def decision_body(path: pathlib.Path, text: str) -> str | None:
    """Return the part of a document that may hold decisions.

    Args:
        path: The document's path.
        text: Its full contents.

    Returns:
        The searchable region, or None when the document has none.
    """
    if path.name == REGISTER:
        # The register holds entries outside a `## Decisions` section.
        # Scan it whole; index rows do not match the header pattern.
        return text
    if "\n## Decisions" in text:
        return text.split("\n## Decisions", 1)[1]
    return None


def empty_fields(chunk: str) -> list[str]:
    """Return the mandatory fields absent from one decision entry.

    Args:
        chunk: The entry's body, header excluded.

    Returns:
        Field labels that are missing or a token gesture.
    """
    missing = []
    for field in DECISION_FIELDS:
        parts = chunk.split(field, 1)
        value = (
            parts[1].split("\n**")[0].strip(" —\n")
            if len(parts) > 1
            else ""
        )
        if len(value) < MIN_FIELD_CHARS:
            missing.append(field)
    return missing


def parse_decisions(
    found: dict, duplicates: list, malformed: list
) -> None:
    """Populate the register and the two problem lists.

    Reports nothing itself, so that parsing stays separable from
    judging.

    Args:
        found: Mapping of number to (file, title, state), mutated.
        duplicates: Collects numbers defined more than once.
        malformed: Collects entries missing a mandatory field.
    """
    for path in markdown_files(DOCS):
        body = decision_body(path, path.read_text(encoding="utf-8"))
        if body is None:
            continue
        entries = list(DECISION_HEADER.finditer(body))
        rel = path.relative_to(ROOT).as_posix()
        for i, match in enumerate(entries):
            number, title, state = match.group(1, 2, 3)
            if number in found:
                where = found[number][0]
                duplicates.append(f"{number}: {rel} and {where}")
            last = i + 1 >= len(entries)
            end = len(body) if last else entries[i + 1].start()
            for field in empty_fields(body[match.end() : end]):
                malformed.append(f"{number} {field} missing or empty")
            found[number] = (rel, title, state)


def collect_decisions() -> dict:
    """Parse every decision and gate on the register's invariants.

    Returns:
        Mapping of decision number to (file, title, state).
    """
    found: dict = collections.OrderedDict()
    duplicates: list[str] = []
    malformed: list[str] = []
    parse_decisions(found, duplicates, malformed)

    gate(
        "decisions: no duplicate D-NNNN across documents",
        not duplicates,
        "; ".join(duplicates),
    )
    gate(
        f"decisions: four fields, each >{MIN_FIELD_CHARS} chars",
        not malformed,
        "; ".join(malformed[:6]),
    )

    numbers = sorted(int(n[2:]) for n in found)
    if numbers:
        low, high = min(numbers), max(numbers)
        gaps = [n for n in range(low, high + 1) if n not in numbers]
        detail = (
            "missing " + ", ".join(f"D-{g:04d}" for g in gaps)
            if gaps
            else f"{len(numbers)} entries, D-{low:04d}..D-{high:04d}"
        )
        gate("decisions: no gaps in the D-NNNN range", not gaps, detail)
    return found


def check_index(found: dict) -> None:
    """Gate that the register indexes exactly what is on disk.

    Args:
        found: Decisions parsed from the documents.
    """
    index = DOCS / REGISTER
    if not index.exists():
        report(
            "decisions: index cross-check",
            f"docs/{REGISTER} not written yet — "
            f"{len(found)} entries would need indexing",
        )
        return
    indexed = set(INDEX_ROW.findall(index.read_text(encoding="utf-8")))
    missing = sorted(set(found) - indexed)
    ghosts = sorted(indexed - set(found))
    detail = (f"not indexed: {missing} " if missing else "") + (
        f"ghosts: {ghosts}" if ghosts else ""
    )
    gate(
        "decisions: index matches disk",
        not missing and not ghosts,
        detail,
    )


def check_links() -> None:
    """Gate that every relative Markdown link resolves.

    ``docs/`` and ``_praxis/`` link into each other; checking one
    alone misses half of them.
    """
    broken: list[str] = []
    pending: list[str] = []
    bases = markdown_files(DOCS) + markdown_files(PRAXIS)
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
        "not measured here — run `complexipy "
        "--max-complexity-allowed 15 tools engine`",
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
    stripped = line.lstrip()
    # A heading cannot be wrapped without becoming two headings.
    if stripped.startswith(("|", "    ", "\t", "#")):
        return False
    longest_token = max((len(t) for t in line.split()), default=0)
    return longest_token <= MD_MAX_COLS


def check_markdown_style() -> None:
    """Gate Markdown width and trailing whitespace.

    Trailing whitespace matters beyond tidiness: two spaces before a
    newline is a Markdown hard break, so an invisible character
    changes how a paragraph renders.
    """
    wide: list[str] = []
    trailing: list[str] = []
    for path in markdown_files(DOCS) + [ROOT / "README.md"]:
        if any(part in MD_EXEMPT_DIRS for part in path.parts):
            continue
        rel = path.relative_to(ROOT).as_posix()
        in_fence = False
        for i, line in enumerate(path.read_text(encoding="utf-8")
                                 .splitlines(), 1):
            if line.lstrip().startswith("```"):
                in_fence = not in_fence
                continue
            if line != line.rstrip():
                trailing.append(f"{rel}:{i}")
            width = prose_width(line)
            if width > MD_MAX_COLS and _wrappable(line, in_fence):
                wide.append(f"{rel}:{i} ({width})")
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
    found = collect_decisions()
    check_index(found)
    check_links()
    check_readme_size()
    check_markdown_style()
    check_python_budget()

    print()
    for number, (where, title, state) in found.items():
        loc = where.replace("docs/", "")
        print(f"        {number}  {state:10} {loc:30} {title[:44]}")

    print(f"\n{len(failures)} failing, {len(reports)} reported.")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
