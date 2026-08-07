# Runs

Derived metrics, one file per run: `praxis-1.json` .. `praxis-3.json`,
`spdd-1.json` .. `spdd-3.json`, written by
[`../measure.py`](../measure.py).

**Raw transcripts are never committed here.** They carry full prompts and
completions, and [`D-0021`](../../docs/design/observability.md) decided that content is not
captured. What lands here is counts, timings and cost -- enough to reproduce every number in the
report, and nothing that was said.

Empty until the first run. A file appearing here before
[`../task/acceptance.feature`](../task/acceptance.feature) has been signed would mean the protocol
was not followed.
