"""Semantic consistency checks over the PRAXIS documentation.

Companion to ``check-docs.py``, which owns the *structural* checks —
encoding, link targets, line budgets, the decision register. Those
catch defects a parser can see. This module catches the other kind: a
document that is well-formed, well-linked and wrong, because it states
a number or a name that a later decision retired.

Split out rather than appended because ``check-docs.py`` sits at its own
published 500-line budget, and raising a limit to fit the code that
enforces limits is how a gate stops meaning anything. Both files fold
into ``engine/doctor.py`` at ladder step 6, where the enumeration in
``design/deterministic-engine.md`` is the inventory of what runs.

The checks, deliberately narrow, each naming its ``doctor`` entry. The
count is not repeated here — it carried "Four" for a step after the
fifth arrived, and the test asserts the length of :func:`run` anyway.

* **Retired values** — a blacklist of numbers and names that decisions
  superseded, each with the documents allowed to still mention it (the
  ones that *record* the retirement). Asserting what must be absent is
  far more precise than validating every number in prose, and precision
  is what keeps a check switched on. ``doctor`` check 13.
* **Required values** — the mirror. A document that records a change
  must keep naming the prior state, so a bulk substitution that
  flattens the record fails by filename. Both strings resolve to real
  directories, so nothing else can see it. ``doctor`` check 12,
  D-0061.
* **Declared counts** — present-tense claims about the repository, read
  back from disk. This is ``doctor`` check 2.
* **Stale exclusions** — a temporary tool exclusion that outlived the
  cause it was granted for. ``doctor`` check 14, D-0050.
* **Status writers** — a whitelist, not a budget, of the documents
  under ``core/`` still instructing a write the engine owns. A budget
  of N admits any N files and can be met by deleting the rule that
  forbids the write; a list fails by filename and shrinks only by
  fixing a document, and a stale entry fails too, so something makes
  it shrink. ``doctor`` check 15, D-0069 and D-0070.

Every check that reads prose skips fenced code, with one exception:
``mermaid`` fences are read.
A shell transcript illustrates; an architecture diagram asserts. Every
stale count this module was written for lived inside a mermaid fence.

No third-party dependencies. Python 3.12+.
"""

from __future__ import annotations

import pathlib
import re

from rules import (
    DECLARED,
    NAMES_THE_WRITER,
    NOT_DISK_CLAIMS,
    PYPROJECT,
    REQUIRED,
    RETIRED,
    STATUS_FILE,
    STATUS_WRITERS,
    WRITE_VERBS,
)

#: A write verb as a whole word, and not as part of a hyphenated
#: identifier. `\b` alone treats a hyphen as a word boundary, so it
#: matched "update" inside `#status-update-protocol` -- a cross-
#: reference to the anchor that documents the write format, read as an
#: instruction to perform it. Found on the check's first run against
#: the real repository, which is the only place that kind of defect
#: shows up: a rule that fires on valid text is a rule someone
#: switches off.
VERB = re.compile(
    r"(?<![-\w])(" + "|".join(WRITE_VERBS) + r")(?![-\w])",
    re.IGNORECASE,
)

MERMAID = "```mermaid"
FENCE = "```"
#: Findings shown inline before the output turns into a wall. The rest
#: are counted, never dropped silently.
SHOWN = 6


def readable_lines(path: pathlib.Path) -> list[tuple[int, str]]:
    """Return the lines of ``path`` that make assertions, numbered.

    Fenced code is skipped, because a shell transcript may legitimately
    show a wrong value as the defect it is demonstrating. ``mermaid``
    fences are kept: a diagram asserts what the system looks like.

    Args:
        path: The Markdown or TOML file to read.

    Returns:
        ``(line_number, text)`` pairs, 1-indexed.
    """
    out: list[tuple[int, str]] = []
    in_fence = False
    fence_is_mermaid = False
    for i, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if line.lstrip().startswith(FENCE):
            if in_fence:
                in_fence = False
            else:
                in_fence = True
                fence_is_mermaid = line.lstrip().startswith(MERMAID)
            continue
        if in_fence and not fence_is_mermaid:
            continue
        out.append((i, line))
    return out


def scanned_files(root: pathlib.Path) -> list[pathlib.Path]:
    """Return every authored document this module reads.

    Args:
        root: Repository root.

    Returns:
        Markdown under ``docs/``, ``core/`` and ``benchmark/``, the
        README, and ``pyproject.toml`` — which states the toolchain in
        prose and so can drift the same way a document can.

    ``benchmark/`` is in scope because it states counts and model
    names that decide whether the MVP is accepted (D-0044). A surface
    excluded from the checks is a surface that drifts unobserved,
    which is the lesson this module exists to encode.
    """
    bases = (root / "docs", root / "core", root / "benchmark")
    files = [
        p
        for base in bases
        if base.exists()
        for p in sorted(base.rglob("*.md"))
        if ".git" not in p.parts
    ]
    files.append(root / "README.md")
    files.append(root / PYPROJECT)
    return [p for p in files if p.exists()]


def _retired_in(path: pathlib.Path, rel: str) -> list[str]:
    """Find retired values named in one file.

    Reads the file once and tests every rule against those lines,
    rather than re-reading per rule.

    Args:
        path: The file to read.
        rel: Its repository-relative POSIX path, used both to skip the
            documents allowed to name a value and to locate the hit.

    Returns:
        One ``path:line 'value' — reason`` string per occurrence.
    """
    lines = readable_lines(path)
    hits: list[str] = []
    for value, why, allowed in RETIRED:
        if any(a in rel for a in allowed):
            continue
        hits.extend(
            f"{rel}:{number} '{value}' — {why}"
            for number, line in lines
            if value in line
        )
    return hits


def check_retired(root: pathlib.Path) -> tuple[str, bool, str]:
    """Assert a superseded value appears only where it is recorded.

    Args:
        root: Repository root.

    Returns:
        A ``(name, ok, detail)`` triple for the caller to report.
    """
    hits: list[str] = []
    for path in scanned_files(root):
        hits.extend(_retired_in(path, path.relative_to(root).as_posix()))
    return (
        "consistency: no retired value outside the document that "
        "records its retirement",
        not hits,
        "; ".join(hits[:SHOWN])
        + (f" (+{len(hits) - SHOWN} more)" if len(hits) > SHOWN else ""),
    )


def _names(path: pathlib.Path, value: str) -> bool:
    """Report whether a file still states a value.

    Args:
        path: The file to read.
        value: The literal string looked for.

    Returns:
        True if ``value`` appears in a line that makes an assertion.
    """
    return any(value in line for _, line in readable_lines(path))


def check_required(root: pathlib.Path) -> tuple[str, bool, str]:
    """Assert a document recording a change still names the prior state.

    The mirror of :func:`check_retired`, and ``doctor`` check 12. A
    bulk path substitution rewrites navigation correctly and flattens
    history silently: both the old and the new string resolve, so
    nothing structural can tell the two apart. Declaring which
    documents must keep the source path is what turns that into a
    named failure. D-0061.

    Args:
        root: Repository root.

    Returns:
        A ``(name, ok, detail)`` triple for the caller to report.
    """
    scanned = {p.relative_to(root).as_posix(): p for p in scanned_files(root)}
    missing: list[str] = []
    for value, why, wanted in REQUIRED:
        for name in wanted:
            hits = [r for r in scanned if r.endswith(name)]
            if not hits:
                missing.append(f"{name} is not on disk -- {why}")
            missing.extend(
                f"{rel} no longer names '{value}' -- {why}"
                for rel in hits
                if not _names(scanned[rel], value)
            )
    return (
        "consistency: a document that records a change still names "
        "the prior state",
        not missing,
        "; ".join(missing[:SHOWN]),
    )


def _counts(
    root: pathlib.Path, sources: tuple[tuple[str, str], ...]
) -> dict[str, int]:
    """Count each disk location a declared-count rule may refer to.

    Args:
        root: Repository root.
        sources: ``(directory, glob)`` pairs; ``*`` counts direct
            children, anything else is matched recursively.

    Returns:
        Directory to entry count. A directory that no longer exists
        counts 0 rather than raising, so that deleting one produces a
        named mismatch instead of a traceback.
    """
    out: dict[str, int] = {}
    for where, glob in sources:
        base = root / where
        if not base.exists():
            out[where] = 0
        elif glob == "*":
            out[where] = len(list(base.iterdir()))
        else:
            out[where] = len(list(base.rglob(glob)))
    return out


def _stated(root: pathlib.Path, pattern: str) -> list[tuple[str, int]]:
    """Collect every disk claim a pattern makes across the documents.

    Args:
        root: Repository root.
        pattern: A regex with one capturing group around the number.

    Returns:
        ``(location, number)`` pairs, where location is
        ``path:line``. Values in :data:`NOT_DISK_CLAIMS` are dropped:
        they are targets and ceilings, not claims about disk.
    """
    rx = re.compile(pattern)
    out: list[tuple[str, int]] = []
    for path in scanned_files(root):
        rel = path.relative_to(root).as_posix()
        for number, line in readable_lines(path):
            for found in rx.finditer(line):
                stated = int(found.group(1))
                if stated not in NOT_DISK_CLAIMS:
                    out.append((f"{rel}:{number}", stated))
    return out


def check_declared(root: pathlib.Path) -> tuple[str, bool, str]:
    """Assert that every stated count corresponds to something real.

    This is ``doctor`` check 2. A count passes if it equals the size of
    any of the locations its phrase could legitimately mean; it fails
    when it matches none of them, which is the state a number reaches
    after the thing it counted changed.

    Args:
        root: Repository root.

    Returns:
        A ``(name, ok, detail)`` triple for the caller to report.
    """
    problems: list[str] = []
    for pattern, sources in DECLARED:
        actual = _counts(root, sources)
        claims = _stated(root, pattern)
        if not claims:
            problems.append(
                f"pattern {pattern!r} matches no claim at all — it "
                f"covered {', '.join(actual)} and now covers nothing"
            )
        legitimate = set(actual.values())
        for location, stated in claims:
            if stated not in legitimate:
                problems.append(
                    f"{location} states {stated}; on disk "
                    + ", ".join(f"{k}={v}" for k, v in actual.items())
                )
    return (
        "consistency: every declared count matches the files on disk",
        not problems,
        "; ".join(problems[:SHOWN]),
    )


def check_exclusions(root: pathlib.Path) -> tuple[str, bool, str]:
    """Assert a temporary tool exclusion has not outlived its cause.

    ``pyproject.toml`` excludes ``.gemini/`` from Ruff because ladder
    step 14 deletes that directory outright and formatting code on its
    way out is waste. The exclusion is correct exactly until the
    directory is gone — after which it is a rule nobody can see the
    reason for. This is the recorded lesson from ``check-docs.py``,
    which once carried an exclusion for five decisions that had since
    been written, and passed green because of it.

    Args:
        root: Repository root.

    Returns:
        A ``(name, ok, detail)`` triple for the caller to report.
    """
    pyproject = (root / PYPROJECT).read_text(encoding="utf-8")
    excluded = '".gemini"' in pyproject
    present = (root / ".gemini").exists()
    stale = excluded and not present
    detail = (
        f"{PYPROJECT} still excludes .gemini/ from Ruff, but the "
        "directory is gone (ladder step 14). Remove the exclusion."
        if stale
        else f".gemini/ present={present}, excluded={excluded}"
    )
    return (
        "consistency: no tool exclusion outlives its cause",
        not stale,
        detail,
    )


def instructs_write(line: str) -> bool:
    """Report whether a line tells someone to write ``status.yaml``.

    Two conditions, and the second is the one that matters. First, a
    write verb appears *before* the file name: English puts a verb
    ahead of its object in an instruction (``update status.yaml``) and
    behind it in an assertion about state (``status.yaml updated``), so
    the order separates a command from a checklist item without either
    having to be marked. Second, the line must not name the engine as
    the writer or forbid the write, because those sentences are the
    target form -- the shape every remaining instruction is being
    rewritten into.

    A heuristic, and said plainly: its precision inside a file already
    on the list is not what the check rests on. What it guarantees is
    that a *new* file instructing the write fails, by name.

    Args:
        line: One line of an authored document.

    Returns:
        True if the line instructs a write.
    """
    where = line.lower().find(STATUS_FILE)
    if where < 0:
        return False
    if any(word in line.lower() for word in NAMES_THE_WRITER):
        return False
    found = VERB.search(line[:where])
    return found is not None


def _instructions(path: pathlib.Path, rel: str) -> list[str]:
    """Report every line of one document that instructs the write.

    Args:
        path: The document to read.
        rel: Its repository-relative path, for the message.

    Returns:
        One ``path:line`` message per instructing line.
    """
    return [
        f"{rel}:{number} instructs writing {STATUS_FILE}"
        for number, line in readable_lines(path)
        if instructs_write(line)
    ]


def check_status_writers(root: pathlib.Path) -> tuple[str, bool, str]:
    """Assert only listed documents under ``core/`` instruct the write.

    The engine is the single writer (D-0028); step 4 makes that true in
    code, and this makes it true in the prose a model executes. The
    list only ever shrinks, and every entry names the step that must
    remove it.

    Scope is ``core/`` and the name says so, because the two trees left
    out are not oversights: ``.gemini/`` and ``.agents/workflows/`` hold
    six more instructing lines, and **ladder step 14 deletes both
    outright**. Rewriting prose on its way to deletion buys nothing, and
    a list of files scheduled to vanish would let this ratchet shorten
    itself without a single document improving.

    Failure is symmetric, which is the half a whitelist usually lacks.
    An unlisted document that instructs fails by filename; a *listed*
    one that has stopped instructing fails too, because the entry has
    become a permission nobody needs and the list can only shrink if
    something makes it shrink. ``classify.md`` left this list by hand in
    the same step that created it -- this is that move, automated
    (D-0070). Corrected and deleted are one case: both mean the entry
    permits something nobody does.

    Args:
        root: Repository root.

    Returns:
        A ``(name, ok, detail)`` triple for the caller to report.
    """
    allowed = tuple(name for name, _ in STATUS_WRITERS)
    hits: list[str] = []
    active: set[str] = set()
    for path in scanned_files(root):
        rel = path.relative_to(root).as_posix()
        if not rel.startswith("core/"):
            continue
        found = _instructions(path, rel)
        listed = next((a for a in allowed if a in rel), "")
        if not listed:
            hits.extend(found)
        elif found:
            active.add(listed)
    hits.extend(
        f"{name} no longer instructs the write -- remove it from "
        "STATUS_WRITERS"
        for name in allowed
        if name not in active
    )
    return (
        f"consistency: only {len(allowed)} listed documents under core/ "
        f"instruct writing {STATUS_FILE}",
        not hits,
        "; ".join(hits[:SHOWN]) or f"list: {', '.join(allowed)}",
    )


def run(root: pathlib.Path) -> list[tuple[str, bool, str]]:
    """Run every semantic check.

    Args:
        root: Repository root.

    Returns:
        One ``(name, ok, detail)`` triple per check, in report order.
    """
    return [
        check_retired(root),
        check_required(root),
        check_declared(root),
        check_exclusions(root),
        check_status_writers(root),
    ]
