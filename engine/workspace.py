"""What every engine module needs, constructed once.

The repository root, the configuration read from it, and a clock. One
object, not a layer: D-0065 says the engine is a pure core behind four
rules, and this is rule 2 -- all I/O enters as a parameter -- given
something to travel in.

Three things go in it, and the reason is the same for all three: each
is a boundary the core must not reach through on its own.

* **The root.** ``tools/check-docs.py`` resolves its root at import
  time, so testing it means rebinding module globals. That is not an
  inconvenience of the test; it is the design defect the test exposed,
  and it is the one this class exists to stop repeating.
* **The configuration.** Read once and passed down, so two modules
  cannot disagree about what ``config.yaml`` said, and so a caller
  cannot quietly read a different file.
* **The clock.** An engine that computes verdicts writes timestamps
  into them. A timestamp taken from ``datetime.now`` inside the core
  makes the core's output untestable without freezing global time.

Nothing here decides anything. The only method that does work reads
one key, and it reads it through ``require`` so a missing
``artifacts.status_file`` fails by name rather than defaulting to a
plausible path (D-0064).
"""

from __future__ import annotations

import dataclasses
import datetime
import pathlib
from collections.abc import Callable

from engine.config import Config, load

#: Returns an ISO-8601 instant. Injected so a test can freeze it.
Clock = Callable[[], str]


def utc_now() -> str:
    """Return the current instant in UTC, ISO-8601, to the second.

    Seconds, not microseconds: these timestamps are read by people
    reconstructing what happened, and six digits of precision on an
    event whose duration is measured in minutes is noise that makes
    two records harder to compare, not easier.
    """
    return (
        datetime.datetime.now(datetime.UTC).replace(microsecond=0).isoformat()
    )


@dataclasses.dataclass(frozen=True)
class Workspace:
    """A repository the engine is operating on."""

    root: pathlib.Path
    config: Config
    now: Clock = utc_now

    @classmethod
    def at(cls, root: pathlib.Path, now: Clock = utc_now) -> Workspace:
        """Build a workspace by reading the configuration under a root.

        Args:
            root: Repository root, containing ``core/config.yaml``.
            now: Clock to use; the real one by default.

        Returns:
            The workspace.

        Raises:
            ConfigError: The configuration is missing or malformed.
        """
        return cls(root=root, config=load(root), now=now)

    @property
    def status_path(self) -> pathlib.Path:
        """Where ``status.yaml`` lives, per ``artifacts.status_file``.

        Resolved from configuration rather than hard-coded, because
        ``config.yaml`` is the single source for it (D-0004) and a
        second copy of the path in code is a second thing to keep
        right.
        """
        relative = self.config.require("artifacts.status_file", str)
        return self.root / relative
