# Stack, types and rules of the run

Everything here is identical for both arms and settled before any run. It is part of the brief:
paste [`requirement.md`](requirement.md) as the first message, and make this file available in the
repository the arm starts from.

## Language and tooling

| | |
|---|---|
| Language | Python, 3.10 or later |
| Package | `kycaccess`, a library — no web server, no CLI, no database |
| Test runner | `pytest` |
| Available | anything in the standard library, plus `pytest` and `hypothesis` |
| Not available | network access of any kind; anything requiring a service to be running |

Python because it is where this project's own guardrail toolchain is already exercised, so a claim
about lint, typing, complexity or mutation on the produced code can be checked immediately rather
than taken on trust. A library and not a service because a port, a process and a startup race are
three sources of run-to-run variance that have nothing to do with the frameworks being compared.

## Greenfield, with the integrations mocked

Both arms start from the **same empty repository**: a `pyproject.toml` naming the package and the
two test dependencies, an empty `kycaccess/`, an empty `tests/`, and this directory's three files.
Nothing else. `git clean -xdf` between runs, so run 2 cannot inherit run 1's thinking.

The verification provider is **mocked, and the arm writes the mock**. That removes credentials,
network flakiness and third-party rate limits from the experiment without removing the thing the
task is actually about: the provider's failure modes are the interesting part, and a fake exercises
them more reliably than the real service would. Each arm ships its own fake for its own tests; the
acceptance suite brings a separate one, which is the point of fixing the interface below.

## The fixed types

The acceptance suite binds to these. Anything not listed is the arm's to design.

```python
from typing import Protocol

class Clock(Protocol):
    def now(self) -> datetime: ...

class IdentityDocument(Protocol):
    number: str            # never logged, never returned in the clear
    country: str           # ISO 3166-1 alpha-2
    image: bytes           # never logged

class VerificationProvider(Protocol):
    def submit(self, document: IdentityDocument) -> str: ...
    # returns a provider reference; may raise ProviderUnavailable

class ProviderCallback(Protocol):
    reference: str         # matches what submit() returned
    outcome: str           # "approved" | "rejected" | "referred"
    issued_at: datetime    # provider-side ordering, not arrival order

class HistoryEntry(Protocol):
    at: datetime
    standing: str          # the standing after this entry
    cause: str
    source: str            # "customer" | "provider" | "system"
```

Failure types, importable from the package root, each a distinct class:

```
AccountExists           SubmissionLimitReached
InvalidCredentials      ProviderUnavailable
NotVerified             InvalidTransition
UnknownToken            UnknownReference
```

### Why fixing the interface is not fixing the design

An interface contract is a requirement — real teams receive them from the consumer of the system.
What it does not settle is anything the frameworks are actually being compared on: layering,
dependency direction, how the state machine is represented, storage, error hierarchy internals,
concurrency handling, test strategy, or where the redaction boundary sits. Those are still open,
and they are what the 5R rubric in [`../scoring/rubric.md`](../scoring/rubric.md) reads.

Leaving the interface open would have meant two incomparable products and a suite that could bind
to neither — or, worse, each arm writing the suite that judges it, which is the failure this whole
protocol exists to avoid.

## The acceptance suite is a referee, not a test layer

[`acceptance.feature`](acceptance.feature) is external to both frameworks and immutable during the
run. It exists to answer one question — is this arm finished? — so that both arms stop on the same
condition. It is not a substitute for either arm's own tests, and its passing is not a quality
score; quality is scored separately and blind.

An arm that edits the feature file has ended its run with a failure, not a pass.

## Recording a run

For each run, record in `benchmark/runs/<arm>-<n>.json` via
[`../measure.py`](../measure.py): the arm, the run number, the session transcript path, the commit
of the produced repository, and the measured metrics. Note anything unusual in a `notes` field —
a stall, a question the arm asked and had to answer itself, a provider fake that turned out to be
generous. Those notes are part of the result.
