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

Four checks, deliberately narrow:

* **Retired values** — a blacklist of numbers and names that decisions
  superseded, each with the documents allowed to still mention it (the
  ones that *record* the retirement). Asserting what must be absent is
  far more precise than validating every number in prose, and precision
  is what keeps a check switched on.
* **Required values** — the mirror. A document that records a change
  must keep naming the prior state, so a bulk substitution that
  flattens the record fails by filename. Both strings resolve to real
  directories, so nothing else can see it. ``doctor`` check 12,
  D-0061.
* **Declared counts** — present-tense claims about the repository, read
  back from disk. This is ``doctor`` check 2.
* **Stale exclusions** — a temporary tool exclusion that outlived the
  cause it was granted for. D-0050.

Both skip fenced code, with one exception: ``mermaid`` fences are read.
A shell transcript illustrates; an architecture diagram asserts. Every
stale count this module was written for lived inside a mermaid fence.

No third-party dependencies. Python 3.12+.
"""

from __future__ import annotations

import pathlib
import re

#: The document that records every retirement, and so is allowed to
#: name all of them. Named once: it appears in most rows below.
REGISTER = "decisions.md"
GUARDRAILS = "guardrails.md"
PYPROJECT = "pyproject.toml"

#: Retired value -> the reason, and the files still allowed to name it.
#: A document that records why something was dropped must be able to
#: say what was dropped. Everything else is drift.
#:
#: Paths are matched as substrings of the POSIX-style relative path.
RETIRED: tuple[tuple[str, str, tuple[str, ...]], ...] = (
    (
        "17 skills",
        "the consolidation target moved to 19 (D-0026)",
        (REGISTER,),
    ),
    (
        "11 agents",
        "the reviewer split moved the target to 12 (D-0026)",
        (REGISTER,),
    ),
    (
        "60% of v2",
        "the MVP is 77% of v2 (mvp.md, ladder)",
        (REGISTER,),
    ),
    (
        "7 consistency checks",
        "doctor's checks are enumerated in deterministic-engine.md, "
        "which is the only place the count exists (D-0004)",
        (REGISTER,),
    ),
    (
        "If ANY criterion matches a higher level",
        "classify promotes on median of size and max of hazard (D-0052)",
        ("mvp.md", REGISTER),
    ),
    (
        "two-criteria minimum",
        "dropped, not built: the median of three already is it (D-0052)",
        ("deterministic-engine.md", "classify.md", REGISTER),
    ),
    (
        "ledger.yaml",
        "the ledger is a projection over telemetry, not a file (D-0017)",
        ("pdcl-loop.md", "observability.md", REGISTER),
    ),
    (
        "antigravity-migration.md",
        "renamed to harness-adapters.md (D-0022)",
        ("harness-adapters.md", REGISTER),
    ),
    (
        "mutmut",
        "cosmic-ray instead: mutmut needs Linux or WSL (D-0046)",
        (GUARDRAILS, REGISTER, PYPROJECT),
    ),
    (
        "jscpd",
        "pylint duplicate-code instead: jscpd needs Node (D-0046)",
        (GUARDRAILS, REGISTER, PYPROJECT),
    ),
    (
        "black + isort",
        "Ruff replaces both (D-0046)",
        (GUARDRAILS, REGISTER),
    ),
    # Both retired Python floors. D-0048 moved it off 3.9 and said "one
    # number in three places, so it cannot drift"; README.md was a
    # fourth place nobody counted and carried 3.9 for two months. A
    # retired value is not retired until something refuses to let it
    # back in. Listed per phrasing rather than as a bare "3.9", which
    # matches unrelated version numbers in the legacy manuals -- a rule
    # that fires on valid text is a rule someone switches off.
    (
        "Python ≥3.9",
        "the floor left 3.9 at D-0048 and is 3.12 at D-0067",
        (GUARDRAILS, REGISTER),
    ),
    (">=3.9", "idem, as pyproject.toml spells it", (GUARDRAILS, REGISTER)),
    (">=3.10", "the floor is 3.12 since D-0067", (GUARDRAILS, REGISTER)),
    ("Python 3.10", "idem, in prose", (GUARDRAILS, REGISTER)),
)

#: Value -> the reason, and the files that must still name it.
#:
#: The mirror of :data:`RETIRED`. That table asserts a value is absent
#: everywhere except the document recording its retirement; this one
#: asserts a value is still present in the documents that record a
#: change. A bulk path substitution rewrites navigational references
#: correctly and flattens the sentences describing the move, because
#: the new path resolves exactly as well as the old one did -- so the
#: link checker, the blacklist and the count checker all pass. Naming
#: the documents that must keep the source path is what makes it
#: visible. D-0061.
#:
#: ``_praxis/`` carries its trailing slash for the same reason the
#: ladder cell demands it: ``_praxis-output/`` is a different
#: directory, and without the slash it would satisfy this check.
REQUIRED: tuple[tuple[str, str, tuple[str, ...]], ...] = (
    (
        "_praxis/",
        "the source path of the step-2 move; a substitution that "
        "rewrites it leaves the record of the move self-referential "
        "(D-0061)",
        ("mvp.md", "harness-adapters.md", "deterministic-engine.md"),
    ),
)

#: Present-tense claims about the repository, and every place on disk
#: that could legitimately be what they are counting.
#:
#: A phrase can be ambiguous without being wrong: "30 workflows" counts
#: the files under ``core/workflows/``, "11 workflows" counts the
#: categories mirrored into ``.agents/``, and both sentences are true.
#: So the assertion is *a stated count corresponds to something that
#: exists*, not *to one particular directory*. Weaker than it first
#: looks, and it still catches the whole defect class: a number that
#: was right once and is now right about nothing.
#:
#: Every pattern must match at least once. A pattern that has stopped
#: matching fails rather than passing vacuously — a check covering
#: nothing prints identically to one covering everything.
DECLARED: tuple[tuple[str, tuple[tuple[str, str], ...]], ...] = (
    (r"(\d+) TOML commands", ((".gemini", "*.toml"),)),
    (r"(\d+) agents", (("core/agents", "*.md"),)),
    (
        r"(\d+) workflows",
        (("core/workflows", "*.md"), (".agents/workflows", "*")),
    ),
    (r"(\d+) templates", (("core/templates", "*"),)),
    (r"(\d+) governance files", (("core/governance", "*"),)),
)

#: Numbers that are targets or ceilings rather than claims about disk.
#: Listed explicitly so that adding one is a visible decision, not a
#: quiet widening of the exemption.
NOT_DISK_CLAIMS = frozenset({12, 13, 18, 19, 20})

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
    ]
