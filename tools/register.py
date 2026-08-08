"""Invariants of the PRAXIS decision register.

The framework requires an ADR of every project it builds and had none
of its own until step 0. These checks are what keep that register from
degrading into a list nobody can trust: a decision that lost its
rejected alternative is a fact, not a decision, and a register whose
index disagrees with disk is worse than no index at all.

Split out of ``check-docs.py`` when that file reached its own published
500-line budget. Raising a limit to fit the code that enforces limits
is how a gate stops meaning anything, so the file was divided instead.

Checks nothing itself. Every function returns ``(name, ok, detail)``
triples for the caller to report, which keeps parsing separable from
judging and lets these fold into ``engine/doctor.py`` at ladder step 6
without carrying a printer along.

No third-party dependencies. Python 3.12+.
"""

from __future__ import annotations

import collections
import pathlib
import re

REGISTER = "decisions.md"

#: Decision number -> (file, title, state, successor, names its part).
#: Named because it is threaded through four functions, and `dict`
#: told the reader nothing about which dict. The successor is the
#: ``D-NNNN`` a revised entry points at, and "" for every other state;
#: the flag records whether the entry names the clause it lost, which
#: only ``partially-superseded`` is required to do.
Register = dict[str, tuple[str, str, str, str, bool]]
Result = tuple[str, bool, str]

DECISION_HEADER = re.compile(
    r"^### (D-\d{4}) · (.+?) — "
    r"(accepted|proposed|partially-superseded|superseded)"
    r" · (\d{4}-\d{2}-\d{2})\s*$",
    re.M,
)
#: The lifecycle pointer `decisions.md` publishes but nothing enforced.
SUPERSEDED_BY = re.compile(r"superseded by (D-\d{4})")
#: The states that must name a successor.
REVISED = ("superseded", "partially-superseded")
#: What a partially superseded entry must name. A decision with two
#: clauses can lose one and keep the other, and "partially" without
#: saying *which* clause is the prose this register exists to replace:
#: it reads as a hedge, and a reader still cannot tell which sentence
#: to stop believing.
IN_PART = "**Superseded in part**"
DECISION_FIELDS = (
    "**Context**",
    "**Decision**",
    "**Rejected**",
    "**Consequences**",
)
#: A field shorter than this is "N/A" wearing a costume.
MIN_FIELD_CHARS = 20
INDEX_ROW = re.compile(r"^\| \[?(D-\d{4})", re.M)
#: Findings shown inline before the output becomes a wall.
SHOWN = 6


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
            parts[1].split("\n**")[0].strip(" —\n") if len(parts) > 1 else ""
        )
        if len(value) < MIN_FIELD_CHARS:
            missing.append(field)
    return missing


def entries_in(body: str) -> list[tuple[str, str, str, str]]:
    """Split one document's decision region into whole entries.

    Extracted from :func:`parse` so that locating an entry and judging
    it are separate concerns; the boundary arithmetic — an entry runs
    to the next header, or to the end of the region — is the part that
    is easy to get subtly wrong and has no business being interleaved
    with the checks.

    Args:
        body: The searchable region, from :func:`decision_body`.

    Returns:
        ``(number, title, state, chunk)`` per entry, in document order,
        where chunk is the body below the header.
    """
    entries = list(DECISION_HEADER.finditer(body))
    out: list[tuple[str, str, str, str]] = []
    for i, match in enumerate(entries):
        last = i + 1 >= len(entries)
        end = len(body) if last else entries[i + 1].start()
        number, title, state = match.group(1, 2, 3)
        out.append((number, title, state, body[match.end() : end]))
    return out


def parse(
    paths: list[pathlib.Path],
    root: pathlib.Path,
    found: Register,
    duplicates: list[str],
    malformed: list[str],
) -> None:
    """Populate the register and the two problem lists.

    Args:
        paths: Documents to scan.
        root: Repository root, for relative locations.
        found: Number to (file, title, state, successor), mutated.
        duplicates: Collects numbers defined more than once.
        malformed: Collects entries missing a mandatory field.
    """
    for path in paths:
        body = decision_body(path, path.read_text(encoding="utf-8"))
        if body is None:
            continue
        rel = path.relative_to(root).as_posix()
        for number, title, state, chunk in entries_in(body):
            if number in found:
                where = found[number][0]
                duplicates.append(f"{number}: {rel} and {where}")
            for field in empty_fields(chunk):
                malformed.append(f"{number} {field} missing or empty")
            pointer = SUPERSEDED_BY.search(chunk)
            found[number] = (
                rel,
                title,
                state,
                pointer.group(1) if pointer else "",
                IN_PART in chunk,
            )


def _gap_result(found: Register) -> list[Result]:
    """Check the numbering for holes.

    A gap means an entry was deleted, and the register's whole value
    rests on entries being appended and never removed.

    Args:
        found: Decisions parsed from the documents.

    Returns:
        One result, or none when the register is empty.
    """
    numbers = sorted(int(n[2:]) for n in found)
    if not numbers:
        return []
    low, high = min(numbers), max(numbers)
    gaps = [n for n in range(low, high + 1) if n not in numbers]
    detail = (
        "missing " + ", ".join(f"D-{g:04d}" for g in gaps)
        if gaps
        else f"{len(numbers)} entries, D-{low:04d}..D-{high:04d}"
    )
    return [("decisions: no gaps in the D-NNNN range", not gaps, detail)]


def _revision_problem(
    number: str,
    entry: tuple[str, str, str, str, bool],
    found: Register,
) -> str:
    """Return why one revised entry is malformed, or "" when it is not.

    Args:
        number: The entry's ``D-NNNN``.
        entry: Its register row.
        found: Every decision, to resolve the successor against.

    Returns:
        A one-line problem, or the empty string.
    """
    _, _, state, successor, in_part = entry
    if not successor:
        return f"{number}: {state}, no successor named"
    if successor == number:
        return f"{number}: supersedes itself"
    if successor not in found:
        return f"{number}: {successor} does not exist"
    if state == "partially-superseded" and not in_part:
        return f"{number}: partially-superseded, no {IN_PART} clause"
    return ""


def _supersede_result(found: Register) -> list[Result]:
    """Check that a revised entry names its successor, and its part.

    ``decisions.md`` publishes the lifecycle — a revised decision is
    marked ``superseded by D-NNNN`` and stays — and nothing enforced
    it: an entry could carry the state with no pointer at all, or
    point at a number never written, and both passed green. The
    convention was prose in the one register whose value is that it
    is not prose.

    ``partially-superseded`` earns a second condition. A decision that
    settled two questions can lose one and keep the other, and the
    register had no way to say so: marking the whole entry dead
    discards a clause still in force, and leaving it accepted
    publishes one that is false. The state resolves that only if it
    names the clause it lost -- otherwise "partially" is a hedge, and
    a hedge is what a reader cannot act on.

    What this cannot do is make anyone mark a decision revised in the
    first place. That judgement stays with the gate audit, and saying
    so is the point: the check removes the failure where the mark is
    made and means nothing, not the one where it is never made.

    Args:
        found: Decisions parsed from the documents.

    Returns:
        One result.
    """
    problems: list[str] = []
    for number, entry in found.items():
        if entry[2] not in REVISED:
            continue
        problem = _revision_problem(number, entry, found)
        if problem:
            problems.append(problem)
    return [
        (
            "decisions: a revised entry names its successor, and its part",
            not problems,
            "; ".join(problems[:SHOWN]),
        )
    ]


def collect(
    paths: list[pathlib.Path], root: pathlib.Path
) -> tuple[Register, list[Result]]:
    """Parse every decision and check the register's invariants.

    Args:
        paths: Documents to scan.
        root: Repository root.

    Returns:
        The register, and the results for the caller to report.
    """
    found: Register = collections.OrderedDict()
    duplicates: list[str] = []
    malformed: list[str] = []
    parse(paths, root, found, duplicates, malformed)

    results: list[Result] = [
        (
            "decisions: no duplicate D-NNNN across documents",
            not duplicates,
            "; ".join(duplicates),
        ),
        (
            f"decisions: four fields, each >{MIN_FIELD_CHARS} chars",
            not malformed,
            "; ".join(malformed[:SHOWN]),
        ),
    ]
    return found, results + _gap_result(found) + _supersede_result(found)


def check_index(docs: pathlib.Path, found: Register) -> Result | None:
    """Check that the register indexes exactly what is on disk.

    Args:
        docs: The ``docs/`` directory.
        found: Decisions parsed from the documents.

    Returns:
        A result, or None when the register file does not exist yet —
        which the caller reports rather than failing, since an index
        that has not been written is a different state from a wrong one.
    """
    index = docs / REGISTER
    if not index.exists():
        return None
    indexed = set(INDEX_ROW.findall(index.read_text(encoding="utf-8")))
    missing = sorted(set(found) - indexed)
    ghosts = sorted(indexed - set(found))
    detail = (f"not indexed: {missing} " if missing else "") + (
        f"ghosts: {ghosts}" if ghosts else ""
    )
    return (
        "decisions: index matches disk",
        not missing and not ghosts,
        detail,
    )
