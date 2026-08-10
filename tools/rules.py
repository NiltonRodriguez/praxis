"""The tables the consistency checks read.

Data, not logic. Split out of ``consistency.py`` on 2026-08-09, when
adding the ``status.yaml`` writer list would have pushed that file past
the 500-line budget it enforces on everything else -- and raising a
limit to fit the code that imposes limits is how a gate stops meaning
anything. The same cut was made once before, when ``check-docs.py``
reached 512 lines and the checks moved out.

The split is not only arithmetic. Every one of these tables grows
monotonically: a decision retires a value and the row stays forever,
because the row is what stops the value coming back. Logic that is
reviewed for what it does does not belong in the same file as data
that is reviewed for what it lists.

Every row is a claim about this repository, so every row needs its
reason written next to it. A blacklist entry without a reason is
indistinguishable from a typo the next reader is afraid to delete.

No third-party dependencies. Python 3.12+.
"""

from __future__ import annotations

#: The document that records every retirement, and so is allowed to
#: name all of them. Named once: it appears in most rows below.
REGISTER = "decisions.md"
GUARDRAILS = "guardrails.md"
PYPROJECT = "pyproject.toml"
OBSERVABILITY = "observability.md"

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
        # Third time this count went stale, second time inside the
        # blacklist meant to catch it: the entry above named 7, and 10
        # walked past it in a mermaid node. Matching is literal, so a
        # blacklist of counts always trails the next number by one.
        # Step 6 folds these tables into doctor and is where the value
        # becomes a pattern.
        "10 consistency checks",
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
    # Step 4 took the output tree out of version control here (D-0060).
    # Two design documents and one governance file had built arguments
    # on this repository's .gitignore saying the opposite, and none of
    # them broke: the deletion is invisible to a link checker, a count
    # checker and a blacklist alike. `observability.md` stays allowed
    # because D-0021's Context is a dated record that cited the
    # property when it held, and editing a register entry to keep its
    # evidence current is how a register stops being worth reading.
    (
        "_praxis-output/` **are version-controlled by design**",
        "step 4 de-versioned the output tree in this repository; the "
        "property belongs to a consuming project, not to the framework "
        "(D-0060)",
        (OBSERVABILITY, REGISTER),
    ),
    (
        "`_praxis-output/status.yaml` is version-controlled",
        "idem -- the framework's own tree is not committed",
        (OBSERVABILITY, REGISTER),
    ),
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

#: The file the engine owns, and the verbs that instruct writing it.
STATUS_FILE = "status.yaml"
WRITE_VERBS = (
    "write",
    "writes",
    "update",
    "updates",
    "updated",
    "set",
    "record",
    "records",
    "append",
)

#: Words that mark a line as naming the writer, or forbidding the write.
#: A sentence containing one of these is describing the rule, not
#: breaking it -- and the distinction matters more than it looks:
#: ``helpers.md`` carries VERDICT-WRITE-1, *"an agent never hand-edits
#: gates.* in status.yaml"*, which a keyword count reads as debt. A
#: metric that counts the prohibition can be satisfied by deleting it.
NAMES_THE_WRITER = ("engine", "never", "not this agent", "do not", "must not")

#: Files still allowed to instruct writing ``status.yaml``, and the
#: ladder step that must remove each one.
#:
#: A ratchet, in the shape of D-0050 -- every temporary exclusion
#: carries a check that outlives it -- applied to a property rather
#: than to an exclusion. "The engine is the single writer of
#: status.yaml" was never false; it was never computable, so it was
#: inherited from step to step until an audit found nine documents
#: telling a model to write the file.
#:
#: A list, deliberately, and not a budget of N files. A budget admits
#: any N files, so a new workflow could add the instruction and stay
#: green as long as another dropped it. A list fails by filename, and
#: the only way to shorten it is to fix a document.
#:
#: Its failure mode, stated before it can happen: a list nobody
#: shortens documents the debt in green, which is worse than not
#: writing it down, because it looks covered. The defence is the step
#: named on every row, and MEMORIA §9 carries the same destination.
#: If this list still holds four entries at step 10, the check is not
#: working -- it is covering.
STATUS_WRITERS: tuple[tuple[str, str], ...] = (
    ("helpers.md", "step 10 -- the always-on layer is restructured there"),
    ("workflows/build/quick-build.md", "step 10 -- surface consolidation"),
    ("workflows/build/quick-spec.md", "step 10 -- surface consolidation"),
    ("agents/project-setup.md", "step 10 -- 16 agents become 12"),
)
# `workflows/task/classify.md` was the fifth entry and came off at
# step 4, in the same step that installed the list. Deliberately: a
# ratchet that has never moved and one that is stuck look identical,
# and a single recorded movement is the cheapest evidence that the
# mechanism works at all. Its line now reads as a prohibition on the
# workflow -- report the block, do not write the file, do not claim it
# was recorded -- which is the shape the four remaining entries are
# being rewritten into.
