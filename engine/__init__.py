"""The PRAXIS deterministic engine.

Everything in this package computes a result the framework would
otherwise ask a model to produce: the phase verdict, the status
file, the consistency report. A module lands here when something
calls it, not before -- `state.py` at ladder step 4, `verdict.py`
at 5, `doctor.py` at 6. Placeholders would put the package in the
designed-not-built state the repository has a column to expose.

The package is created empty for one reason: mypy, complexipy,
radon and pylint take a path, and a path that does not exist is an
error rather than an empty result. Wiring those gates now means the
first module written here is also the first module checked. Four of
the eight gates named in pyproject.toml pointed at `tools` alone
until 2026-08-08, so a new package could have arrived untyped, over
the complexity ceiling and duplicated without any of them saying so.
See D-0047: the framework runs its own guardrails.
"""
