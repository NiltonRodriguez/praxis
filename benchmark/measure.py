"""Turn Claude Code session transcripts into benchmark metrics.

The instrument for both arms, and deliberately external to both
frameworks. PRAXIS emits its own telemetry and the baseline emits
none; letting either side account for itself would make a
contestant its own referee. That is D-0014 -- the judge is not the
author -- generalised from the judge to the instrument.

The harness transcript records, for every assistant message, the
model that produced it, token usage split by kind, an ISO-8601
timestamp, and whether the message belongs to a subagent. Three
things follow that a stopwatch cannot give:

* wall clock without human timing error;
* subagent turns counted rather than missed, which matters because
  PRAXIS delegates judgement to isolated subagents (D-0025);
* cost computed twice -- as run, with each framework paying for the
  routing it chose, and normalised, with every token priced alike.
  The first says which costs less; the second says which spends
  fewer tokens. Reporting one alone confuses the two.

Prices come from prices.json, pinned, never looked up at run time.

PRAXIS telemetry still explains a result -- which phase cost what,
how many attempts per gate. It never produces one. Where the two
sources disagree, that is a defect in telemetry.py worth having.

No third-party dependencies. Python 3.10+.

    python benchmark/measure.py --arm praxis --run 1 \
        --session ~/.claude/projects/<slug>/<id>.jsonl \
        --out benchmark/runs/praxis-1.json
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import pathlib
from collections.abc import Iterator
from dataclasses import asdict, dataclass, field
from typing import Any

#: Prices are quoted per million tokens.
PER_UNIT = 1_000_000
DEFAULT_PRICES = pathlib.Path(__file__).with_name("prices.json")
PRICE_KEYS = (
    "input",
    "output",
    "cache_read",
    "cache_write_5m",
    "cache_write_1h",
)


@dataclass
class ModelUsage:
    """Token totals attributed to one model."""

    messages: int = 0
    input: int = 0
    output: int = 0
    cache_read: int = 0
    cache_write_5m: int = 0
    cache_write_1h: int = 0


@dataclass
class Session:
    """Everything measured from one or more transcripts."""

    models: dict[str, ModelUsage] = field(default_factory=dict)
    started: str = ""
    ended: str = ""
    assistant_messages: int = 0
    subagent_messages: int = 0
    user_prompts: int = 0


def _int(source: dict[str, Any], key: str) -> int:
    """Read one integer field.

    Args:
        source: Any mapping from the transcript.
        key: Field name.

    Returns:
        The value as an integer; missing and null both read zero.
    """
    return int(source.get(key) or 0)


def _records(path: pathlib.Path) -> Iterator[dict[str, Any]]:
    """Yield the JSON records of a transcript.

    A transcript being written while it is read can end in a half
    line. Skipping it is correct; failing on it would lose a run.

    Args:
        path: The ``.jsonl`` transcript written by the harness.

    Yields:
        One decoded record per readable line.
    """
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            text = line.strip()
            if not text:
                continue
            try:
                data: Any = json.loads(text)
            except json.JSONDecodeError:
                continue
            if isinstance(data, dict):
                yield data


def _add_usage(bucket: ModelUsage, usage: dict[str, Any]) -> None:
    """Fold one message's usage into a per-model bucket.

    Cache writes are split by time to live because the two are
    priced differently; where the split is absent the whole is
    charged at the shorter, cheaper rate.

    Args:
        bucket: The totals for the model that produced the message.
        usage: The message's ``usage`` object.
    """
    bucket.messages += 1
    bucket.input += _int(usage, "input_tokens")
    bucket.output += _int(usage, "output_tokens")
    bucket.cache_read += _int(usage, "cache_read_input_tokens")
    created = usage.get("cache_creation")
    if isinstance(created, dict) and created:
        bucket.cache_write_1h += _int(created, "ephemeral_1h_input_tokens")
        bucket.cache_write_5m += _int(created, "ephemeral_5m_input_tokens")
    else:
        bucket.cache_write_5m += _int(usage, "cache_creation_input_tokens")


def _fold_assistant(session: Session, record: dict[str, Any]) -> None:
    """Fold one assistant record into the session totals.

    Args:
        session: Totals accumulated so far.
        record: A transcript record whose ``type`` is ``assistant``.
    """
    message = record.get("message")
    if not isinstance(message, dict):
        return
    usage = message.get("usage")
    if not isinstance(usage, dict):
        return
    model = str(message.get("model") or "unknown")
    _add_usage(session.models.setdefault(model, ModelUsage()), usage)
    session.assistant_messages += 1
    if record.get("isSidechain"):
        session.subagent_messages += 1


def _is_human_turn(record: dict[str, Any]) -> bool:
    """Tell a typed prompt from a tool result.

    Both arrive as records of type ``user``, and counting them
    together overstates human effort by an order of magnitude. Only
    the first is a command someone had to write, which is the
    number the interaction model is judged on.

    Args:
        record: A transcript record whose ``type`` is ``user``.

    Returns:
        True when a person wrote it.
    """
    if record.get("isSidechain"):
        return False
    message = record.get("message")
    if not isinstance(message, dict):
        return False
    content = message.get("content")
    if isinstance(content, str):
        return bool(content.strip())
    if not isinstance(content, list):
        return False
    kinds = {b.get("type") for b in content if isinstance(b, dict)}
    return "text" in kinds and "tool_result" not in kinds


def read_session(path: pathlib.Path) -> Session:
    """Measure one transcript.

    Args:
        path: The ``.jsonl`` transcript written by the harness.

    Returns:
        Token totals per model, wall-clock bounds and turn counts.
    """
    session = Session()
    for record in _records(path):
        stamp = str(record.get("timestamp") or "")
        if stamp:
            session.started = min(session.started or stamp, stamp)
            session.ended = max(session.ended, stamp)
        kind = record.get("type")
        if kind == "assistant":
            _fold_assistant(session, record)
        elif kind == "user" and _is_human_turn(record):
            session.user_prompts += 1
    return session


def merge(sessions: list[Session]) -> Session:
    """Combine the sessions of one run.

    A run that was resumed spans more than one transcript. Wall
    clock spans the whole run, gaps included: an arm that stalled
    waiting on something spent that time.

    Args:
        sessions: Measured transcripts, in any order.

    Returns:
        One session covering all of them.
    """
    total = Session()
    for part in sessions:
        for name, usage in part.models.items():
            into = total.models.setdefault(name, ModelUsage())
            for key, value in asdict(usage).items():
                setattr(into, key, getattr(into, key) + value)
        if part.started:
            total.started = min(total.started or part.started, part.started)
        total.ended = max(total.ended, part.ended)
        total.assistant_messages += part.assistant_messages
        total.subagent_messages += part.subagent_messages
        total.user_prompts += part.user_prompts
    return total


def _moment(stamp: str) -> dt.datetime:
    """Parse an ISO-8601 stamp that may end in ``Z``.

    Args:
        stamp: The timestamp as the harness wrote it.

    Returns:
        An aware datetime.
    """
    return dt.datetime.fromisoformat(stamp.replace("Z", "+00:00"))


def elapsed_seconds(session: Session) -> float:
    """Wall clock from the first record to the last.

    Args:
        session: A measured session.

    Returns:
        Seconds, or zero when the session carries no timestamps.
    """
    if not session.started or not session.ended:
        return 0.0
    return (_moment(session.ended) - _moment(session.started)).total_seconds()


def cost(
    models: dict[str, ModelUsage],
    prices: dict[str, dict[str, float]],
    uniform: str = "",
) -> float:
    """Total cost of a run.

    Args:
        models: Per-model token totals.
        prices: Model id to price row, per million tokens.
        uniform: When set, price every model with this row. That is
            the token-efficiency figure, blind to routing.

    Returns:
        Cost in the currency of the pinned table.
    """
    total = 0.0
    for name, usage in models.items():
        row = prices[uniform or name]
        counts = asdict(usage)
        for key in PRICE_KEYS:
            total += counts[key] * row[key]
    return total / PER_UNIT


def build_report(
    session: Session,
    prices: dict[str, Any],
    meta: dict[str, Any],
) -> dict[str, Any]:
    """Assemble the record written for one run.

    Args:
        session: The merged session for the run.
        prices: The pinned price table, already loaded.
        meta: Arm, run number, transcript paths and any note.

    Returns:
        A JSON-ready mapping.
    """
    table: dict[str, dict[str, float]] = prices["models"]
    basis: str = prices["normalised_on"]
    return {
        **meta,
        "prices_version": prices["version"],
        "started": session.started,
        "ended": session.ended,
        "elapsed_seconds": round(elapsed_seconds(session), 3),
        "user_prompts": session.user_prompts,
        "assistant_messages": session.assistant_messages,
        "subagent_messages": session.subagent_messages,
        "tokens_by_model": {
            name: asdict(usage) for name, usage in session.models.items()
        },
        "cost_as_run": round(cost(session.models, table), 6),
        "cost_normalised": round(cost(session.models, table, basis), 6),
        "normalised_on": basis,
    }


def _parser() -> argparse.ArgumentParser:
    """Build the command line.

    Returns:
        The configured parser.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--arm", required=True, help="praxis or spdd")
    parser.add_argument("--run", required=True, type=int, help="1, 2 or 3")
    parser.add_argument(
        "--session",
        required=True,
        action="append",
        metavar="PATH",
        help="transcript .jsonl; repeat for a resumed run",
    )
    parser.add_argument("--out", required=True, metavar="PATH")
    parser.add_argument("--prices", default=str(DEFAULT_PRICES))
    parser.add_argument("--note", default="", help="anything unusual")
    return parser


def main() -> int:
    """Measure one run and write its record.

    Returns:
        Zero on success; one when a model has no pinned price.
    """
    args = _parser().parse_args()
    prices: dict[str, Any] = json.loads(
        pathlib.Path(args.prices).read_text(encoding="utf-8")
    )
    paths = [pathlib.Path(p).expanduser() for p in args.session]
    session = merge([read_session(p) for p in paths])

    missing = sorted(set(session.models) - set(prices["models"]))
    if missing:
        print("no pinned price for: " + ", ".join(missing))
        print(f"add it to {args.prices} before reporting this run")
        return 1

    report = build_report(
        session,
        prices,
        {
            "arm": args.arm,
            "run": args.run,
            "sessions": [p.name for p in paths],
            "note": args.note,
        },
    )
    out = pathlib.Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

    print(f"{args.arm} run {args.run} -> {out}")
    print(f"  wall clock       {report['elapsed_seconds'] / 60:.1f} min")
    print(f"  user prompts     {report['user_prompts']}")
    print(f"  subagent turns   {report['subagent_messages']}")
    print(f"  cost as run      {report['cost_as_run']:.4f}")
    print(f"  cost normalised  {report['cost_normalised']:.4f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
