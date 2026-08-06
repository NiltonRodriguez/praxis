#!/usr/bin/env python3
"""Self-consistency checks for the PRAXIS documentation.

Standalone on purpose. This is the seed of `engine doctor` (roadmap step 12): when the
engine package exists, these checks move into `engine/doctor.py` and this file is removed.
It lives in `tools/` rather than `engine/` so as not to imply a half-built engine package.

Every defect it catches was a defect that was actually present in the repository at some
point, found by reading. Reading does not scale and does not repeat.

    python tools/check-docs.py            # from the repository root
    echo $?                               # 0 = no failures

Checks, mirroring the three gate states the framework itself defines in
docs/design/guardrails.md — a check never disappears from the output:

    pass / fail   binding
    report        measured and shown, not judged (link targets still to be written)

No third-party dependencies. Python 3.9+.
"""
from __future__ import annotations

import collections
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"

# Link targets that do not exist yet because the document is still to be written.
# Reported, never hidden. Remove an entry the moment its file lands.
PENDING_TARGETS = {
    "decisions.md",          # docs/decisions.md — step-0 deliverable 8
}

MOJIBAKE = ("Ã¢", "â", "Ã¯", "Ã±", "�")

DECISION_HEADER = re.compile(
    r"^### (D-\d{4}) · (.+?) — (accepted|proposed|superseded) · (\d{4}-\d{2}-\d{2})\s*$", re.M
)
DECISION_FIELDS = ("**Context**", "**Decision**", "**Rejected**", "**Consequences**")
MIN_FIELD_CHARS = 20  # a field shorter than this is "N/A" wearing a costume
LINK = re.compile(r"\[[^\]]+\]\(([^)\s]+)\)")

failures: list[str] = []
reports: list[str] = []


def gate(name: str, ok: bool, detail: str = "") -> None:
    print(f"{'pass' if ok else 'FAIL':>6}  {name}" + (f"\n        {detail}" if detail else ""))
    if not ok:
        failures.append(name)


def report(name: str, detail: str) -> None:
    """Measured and shown, neither passing nor failing. See guardrails.md § three gate states."""
    print(f"{'report':>6}  {name}\n        {detail}")
    reports.append(name)


def markdown_files(base: pathlib.Path) -> list[pathlib.Path]:
    return sorted(p for p in base.rglob("*.md") if ".git" not in p.parts)


# --------------------------------------------------------------------------- encoding
def check_encoding() -> None:
    bad = []
    for f in markdown_files(ROOT):
        raw = f.read_bytes()
        rel = f.relative_to(ROOT).as_posix()
        if raw[:3] == b"\xef\xbb\xbf":
            bad.append(f"{rel}: UTF-8 BOM")
            continue
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError as exc:
            bad.append(f"{rel}: not valid UTF-8 ({exc.reason})")
            continue
        bad += [f"{rel}: mojibake {m!r}" for m in MOJIBAKE if m in text]
    gate("encoding: UTF-8, no BOM, no mojibake", not bad, "; ".join(bad[:5]))


# -------------------------------------------------------------------- decision register
def collect_decisions() -> "collections.OrderedDict[str, tuple[str, str, str]]":
    found: collections.OrderedDict[str, tuple[str, str, str]] = collections.OrderedDict()
    duplicates, malformed = [], []

    for f in markdown_files(DOCS):
        text = f.read_text(encoding="utf-8")
        if "\n## Decisions" not in text:
            continue
        body = text.split("\n## Decisions", 1)[1]
        entries = list(DECISION_HEADER.finditer(body))
        for i, match in enumerate(entries):
            number, title, state = match.group(1), match.group(2), match.group(3)
            rel = f.relative_to(ROOT).as_posix()
            if number in found:
                duplicates.append(f"{number}: {rel} and {found[number][0]}")
            end = entries[i + 1].start() if i + 1 < len(entries) else len(body)
            chunk = body[match.end():end]
            for field in DECISION_FIELDS:
                parts = chunk.split(field, 1)
                value = parts[1].split("\n**")[0].strip(" —\n") if len(parts) > 1 else ""
                if len(value) < MIN_FIELD_CHARS:
                    malformed.append(f"{number} {field} missing or empty")
            found[number] = (rel, title, state)

    gate("decisions: no duplicate D-NNNN across documents", not duplicates,
         "; ".join(duplicates))
    gate(f"decisions: four fields present, each >{MIN_FIELD_CHARS} chars", not malformed,
         "; ".join(malformed[:6]))

    numbers = sorted(int(n[2:]) for n in found)
    if numbers:
        gaps = [n for n in range(min(numbers), max(numbers) + 1) if n not in numbers]
        gate("decisions: no gaps in the D-NNNN range", not gaps,
             "missing " + ", ".join(f"D-{g:04d}" for g in gaps) if gaps else
             f"{len(numbers)} entries, D-{min(numbers):04d}..D-{max(numbers):04d}")
    return found


def check_index(found) -> None:
    """docs/decisions.md must index exactly the entries on disk: no gaps, no ghosts."""
    index = DOCS / "decisions.md"
    if not index.exists():
        report("decisions: index cross-check",
               "docs/decisions.md not written yet (step-0 deliverable 8) — "
               f"{len(found)} entries on disk would need indexing")
        return
    text = index.read_text(encoding="utf-8")
    indexed = set(re.findall(r"D-\d{4}", text))
    missing = sorted(set(found) - indexed)
    ghosts = sorted(indexed - set(found) - {f"D-{n:04d}" for n in range(1, 6)})
    gate("decisions: index matches disk", not missing and not ghosts,
         (f"not indexed: {missing} " if missing else "") + (f"ghosts: {ghosts}" if ghosts else ""))


# ------------------------------------------------------------------------------ links
def check_links() -> None:
    broken, pending = [], []
    for f in markdown_files(DOCS):
        for match in LINK.finditer(f.read_text(encoding="utf-8")):
            target = match.group(1)
            if target.startswith(("http://", "https://", "#", "mailto:")):
                continue
            path = target.split("#")[0]
            if (f.parent / path).exists():
                continue
            entry = f"{f.relative_to(ROOT).as_posix()} -> {target}"
            (pending if pathlib.PurePosixPath(path).name in PENDING_TARGETS else broken).append(entry)

    gate("links: relative links in docs/ resolve", not broken, "; ".join(broken))
    if pending:
        report("links: targets pending a future deliverable",
               f"{len(pending)} link(s) to " + ", ".join(sorted(PENDING_TARGETS)))


# ------------------------------------------------------------------------------- sizes
def check_readme_size(limit: int = 200) -> None:
    readme = ROOT / "README.md"
    lines = len(readme.read_text(encoding="utf-8").splitlines())
    gate(f"README.md is at most {limit} lines", lines <= limit, f"{lines} lines")


def main() -> int:
    print(f"PRAXIS documentation checks — {ROOT}\n")
    check_encoding()
    found = collect_decisions()
    check_index(found)
    check_links()
    check_readme_size()

    print()
    for number, (where, title, state) in found.items():
        print(f"        {number}  {state:10} {where.replace('docs/', ''):32} {title[:48]}")

    print(f"\n{len(failures)} failing, {len(reports)} reported.")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
