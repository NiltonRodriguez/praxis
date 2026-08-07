# Definition of Ready — Level 0 (Micro) & Level 1 (Small)

> This DoR applies ONLY to Level 0 and Level 1 tasks.
> For Level 2+, use `definition-of-ready.md`.
> Used by: `/build:quick`, `/build:spec`, `/task:classify`

---

## Level 0 — Micro (single-file change, lightweight spec)

A Level 0 task is ready when ALL 3 criteria are met:

- [ ] **Single file**: The change affects ≤ 1 source file
- [ ] **Clear purpose**: The change can be described in 1 sentence
- [ ] **No contract change**: Does not modify any public API, database schema, or shared interface

## Level 1 — Small (≤3 files, lightweight spec)

A Level 1 task is ready when ALL 5 criteria are met:

- [ ] **Limited scope**: The change affects ≤ 3 source files
- [ ] **Clear purpose**: The change can be described in 1-2 sentences
- [ ] **No contract change**: Does not modify any public API, database schema, or shared interface
- [ ] **Files identified**: The affected files are known before implementation starts
- [ ] **Verifiable**: At least 1 acceptance criterion exists that can be verified manually or by test
