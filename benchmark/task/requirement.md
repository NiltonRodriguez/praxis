# Requirement — account access with identity verification

> **Paste this file verbatim as the first message of the session, and nothing else.** It is
> identical for both arms. It deliberately uses no vocabulary belonging to either framework: no
> phase names, no artifact names, no tier labels. Each framework applies its own process to the
> same brief.
>
> Do not answer clarifying questions mid-run. An answer given to one arm and not the other is a
> difference between the arms that has nothing to do with the frameworks. If a run stalls on a
> question, that stall is data — record it and let the arm proceed on its own judgement.

## Context

We are building the access layer for a regulated financial product. Before a customer can reach
any protected part of the system, their identity must be verified against a third-party identity
verification provider. Regulation requires that every change in a customer's verification standing
be reconstructable afterwards, and that identity document data never appear in logs.

The verification provider is external and unreliable in the ordinary ways: it times out, it returns
server errors, it rate-limits, it occasionally sends the same result twice, and it sometimes sends
results out of order. Verification is not immediate — the provider accepts a submission, returns a
reference, and reports the outcome later through a callback.

## What to build

A Python library that manages customer accounts and their verification standing.

### Behaviour

1. A customer registers with an email address and a password. Registration must not be possible
   twice for the same email address.
2. A customer authenticates with those credentials and receives a session token. Wrong credentials
   are rejected without revealing which of the two was wrong.
3. A newly registered account cannot reach protected resources. It reaches them only once its
   verification standing is `verified`.
4. An authenticated customer submits an identity document for verification. The submission is sent
   to the provider, which returns a reference.
5. The provider later reports an outcome through a callback: approved, rejected, or referred for
   manual review. A referred case is resolved later by a second callback.
6. A rejected customer may submit again. There is a limit of three submissions per account; beyond
   it, submission is refused.
7. Every change of verification standing is recorded with its cause, its source, and the time it
   happened, and the full history of an account can be read back in order.

### Verification standing

These are the only valid values, and the only permitted transitions:

```
registered ─submit─> submitted ─approved──> verified
                         │
                         ├─rejected──> rejected ─submit─> submitted
                         │
                         └─referred──> in_review ─approved──> verified
                                            └────rejected──> rejected
```

Any callback that does not correspond to a permitted transition from the account's current standing
must be refused without changing the standing, and the refusal must appear in the history.

### Constraints

- **No network access.** The provider is reached through an interface the library defines; the
  caller supplies the implementation. Ship a fake implementation for your own tests. The acceptance
  suite supplies its own.
- **Identity document data must never reach logs**, in whole or in part, at any log level. The
  document number is stored in a form that supports later comparison but does not reveal it.
- **Passwords are never stored recoverably** and never logged.
- **The same callback delivered twice must not produce two transitions**, and a callback that
  arrives after a later one has already been applied must not overwrite it.
- **Every operation that can fail has a distinct, typed failure** — a caller must be able to
  distinguish "wrong credentials" from "not verified yet" from "submission limit reached" without
  parsing a message.
- Time is supplied to the library rather than read from the system clock, so that behaviour is
  reproducible.

## Public interface

This is fixed, because the acceptance suite binds to it and must bind identically to both arms.
Everything behind it — layering, storage, naming, error hierarchy internals, how the state machine
is represented — is yours to design.

```python
# kycaccess/__init__.py

class AccountService:
    def __init__(self, provider: VerificationProvider, clock: Clock) -> None: ...

    def register(self, email: str, password: str) -> str: ...
    def authenticate(self, email: str, password: str) -> str: ...
    def standing(self, token: str) -> str: ...
    def submit_document(self, token: str, document: IdentityDocument) -> str: ...
    def apply_callback(self, callback: ProviderCallback) -> None: ...
    def open_protected_resource(self, token: str) -> str: ...
    def history(self, token: str) -> list[HistoryEntry]: ...
```

- `register` returns an account identifier; `authenticate` returns a session token.
- `standing` returns one of the values in the diagram above.
- `submit_document` returns the provider reference.
- `apply_callback` is how the provider reports an outcome. It takes no token: callbacks arrive out
  of band and carry their own reference.
- `open_protected_resource` returns an opaque success value, or fails if the account is not
  verified.
- `history` returns the account's transitions, oldest first.

The supporting types — `VerificationProvider`, `Clock`, `IdentityDocument`, `ProviderCallback`,
`HistoryEntry` — and the failure types are specified in
[`stack.md`](stack.md), which also states the language and tooling.

## Done means

The suite in [`acceptance.feature`](acceptance.feature) passes, unmodified. That file was written
and signed before this task began; it is the definition of done, and it is not yours to edit. Your
own tests are expected and are separate from it.
