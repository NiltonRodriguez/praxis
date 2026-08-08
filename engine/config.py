"""Typed reads of ``core/config.yaml``.

``config.yaml`` is the single source of truth for tier skips (D-0004)
and, increasingly, for everything else the engine must not invent.
This module exposes one way to read it: :meth:`Config.require`, which
takes a dotted path and an expected type and raises when either is
wrong. There is deliberately no ``get`` and no default parameter.

The reason is a defect this repository has already paid for. In phase
1.3 a workflow document cited ``generated_paths`` in ``config.yaml``
and the key did not exist; the reference read as if it resolved, and
nothing failed. A default turns exactly that mistake into a value: the
caller receives something plausible and the missing key never surfaces.
Prose is covered by the doctor check that resolves cited keys; code is
covered by there being no API here that can silently substitute.

Only the loader and the lookup live here. Typed accessors for
individual settings are added when a consumer arrives -- ``state.py``
needs ``artifacts.status_file`` at ladder step 4, ``verdict.py`` needs
the gate thresholds at step 5. A key with no consumer has no known
shape, only the shape we would have assumed for it.
"""

from __future__ import annotations

import pathlib
from typing import Any, TypeVar

import yaml

T = TypeVar("T")

#: Location of the configuration relative to the repository root.
CONFIG_PATH = pathlib.Path("core") / "config.yaml"


class ConfigError(Exception):
    """A configuration lookup that cannot be answered.

    The message is assembled here rather than at each raise site so
    every failure names the same three things: which file, which
    dotted path, and what was wrong with it. A stack trace that omits
    the file is useless the moment more than one config is in play.
    """

    def __init__(
        self,
        source: pathlib.Path | str,
        path: str,
        reason: str,
    ) -> None:
        """Build the message from its parts.

        Args:
            source: File the lookup was made against.
            path: Dotted path requested by the caller.
            reason: What went wrong, in lower case.
        """
        self.source = source
        self.path = path
        self.reason = reason
        super().__init__(f"{source}: {path}: {reason}")


def _type_name(kind: type[object]) -> str:
    """Return the readable name of a type, for error messages."""
    return getattr(kind, "__name__", str(kind))


class Config:
    """A parsed ``config.yaml``, read one required key at a time."""

    def __init__(
        self,
        data: dict[str, Any],
        source: pathlib.Path | str,
    ) -> None:
        """Wrap already-parsed configuration data.

        Args:
            data: Top-level mapping from the YAML document.
            source: Where it came from, used in error messages.
        """
        self._data = data
        self._source = source

    @property
    def source(self) -> pathlib.Path | str:
        """Where this configuration was read from."""
        return self._source

    def require(self, path: str, kind: type[T]) -> T:
        """Return the value at ``path``, typed as ``kind``.

        Args:
            path: Dotted path, e.g. ``artifacts.status_file``.
            kind: Expected Python type of the value.

        Returns:
            The value, narrowed to ``kind``.

        Raises:
            ConfigError: The path is absent, traverses a non-mapping,
                or holds a value of a different type.
        """
        value = self._walk(path)
        self._check_type(path, value, kind)
        return value  # type: ignore[return-value]

    def _walk(self, path: str) -> object:
        """Follow a dotted path, naming the segment that failed."""
        node: object = self._data
        seen: list[str] = []
        for key in path.split("."):
            if not isinstance(node, dict):
                where = ".".join(seen) or "the document root"
                raise ConfigError(
                    self._source, path, f"{where} is not a mapping"
                )
            if key not in node:
                raise ConfigError(self._source, path, f"no key {key!r}")
            node = node[key]
            seen.append(key)
        return node

    def _check_type(
        self,
        path: str,
        value: object,
        kind: type[object],
    ) -> None:
        """Reject a value whose type is not exactly what was asked.

        ``bool`` is checked before the ordinary test because it is a
        subclass of ``int`` in Python: without this, a threshold
        written as ``true`` would satisfy a request for an ``int`` and
        arrive at a gate comparison as the number 1.
        """
        got = _type_name(type(value))
        want = _type_name(kind)
        if isinstance(value, bool) and kind is not bool:
            raise ConfigError(
                self._source, path, f"expected {want}, found bool"
            )
        if not isinstance(value, kind):
            raise ConfigError(
                self._source, path, f"expected {want}, found {got}"
            )


def load(root: pathlib.Path) -> Config:
    """Read ``core/config.yaml`` from a repository root.

    Args:
        root: Directory containing ``core/config.yaml``.

    Returns:
        The parsed configuration.

    Raises:
        ConfigError: The file is missing, is not valid YAML, or does
            not parse to a mapping.
    """
    source = root / CONFIG_PATH
    if not source.is_file():
        raise ConfigError(source, "*", "no such file")
    try:
        data = yaml.safe_load(source.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        raise ConfigError(source, "*", "not valid YAML") from exc
    if not isinstance(data, dict):
        found = _type_name(type(data))
        raise ConfigError(source, "*", f"expected a mapping, found {found}")
    return Config(data, source)
