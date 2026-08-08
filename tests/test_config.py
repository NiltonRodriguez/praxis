"""Behaviour of ``engine.config``.

Every test here goes through the public surface -- ``load``,
``require``, ``source`` -- and never touches ``_walk`` or
``_check_type``. That is not style: ``tools/check-docs.py`` is
absorbed into ``engine/doctor.py`` at ladder step 6, and a suite
written against private helpers dies with the move it was supposed to
make safe. Written against behaviour, the same assertions survive and
become the acceptance criteria for the absorption.
"""

from __future__ import annotations

import pathlib
from collections.abc import Callable

import pytest

from engine.config import Config, ConfigError, load

Writer = Callable[[str, str], pathlib.Path]

#: The coverage floor written into SAMPLE below.
SAMPLE_COVERAGE_LINES = 80

SAMPLE = """
project:
  default_level: auto
  phase_skip_rules:
    level_0: [discover, validate]
    level_3: []
gates:
  test_coverage:
    lines: 80
  strict: true
artifacts:
  status_file: "_praxis-output/status.yaml"
"""


@pytest.fixture
def cfg(write: Writer, tmp_path: pathlib.Path) -> Config:
    """A configuration loaded from a throwaway repository."""
    write("core/config.yaml", SAMPLE)
    return load(tmp_path)


def test_load_reads_the_file_under_core(
    write: Writer, tmp_path: pathlib.Path
) -> None:
    """``load`` resolves ``core/config.yaml`` beneath the given root."""
    written = write("core/config.yaml", SAMPLE)
    assert load(tmp_path).source == written


def test_load_without_the_file_names_the_path_it_looked_for(
    tmp_path: pathlib.Path,
) -> None:
    """A missing config says where it was expected, not just that."""
    with pytest.raises(ConfigError) as caught:
        load(tmp_path)
    message = str(caught.value)
    assert "config.yaml" in message
    assert "no such file" in message


def test_load_rejects_a_document_that_is_not_a_mapping(
    write: Writer, tmp_path: pathlib.Path
) -> None:
    """A YAML list parses fine and is still not a configuration."""
    write("core/config.yaml", "- one\n- two\n")
    with pytest.raises(ConfigError) as caught:
        load(tmp_path)
    assert "expected a mapping" in str(caught.value)


def test_load_rejects_malformed_yaml(
    write: Writer, tmp_path: pathlib.Path
) -> None:
    """A parse error is reported as configuration, not a traceback."""
    write("core/config.yaml", "project:\n  - unclosed: [\n")
    with pytest.raises(ConfigError) as caught:
        load(tmp_path)
    assert "not valid YAML" in str(caught.value)


def test_require_returns_a_nested_value(cfg: Config) -> None:
    """A dotted path walks nested mappings."""
    assert cfg.require("artifacts.status_file", str) == (
        "_praxis-output/status.yaml"
    )
    assert (
        cfg.require("gates.test_coverage.lines", int) == SAMPLE_COVERAGE_LINES
    )


def test_require_returns_an_empty_list_as_a_value(cfg: Config) -> None:
    """An empty list is a decision, not an absence.

    ``level_3: []`` means "skip nothing at level 3". A reader that
    treated it as missing would fall back to a default and silently
    skip phases the configuration explicitly enabled.
    """
    assert cfg.require("project.phase_skip_rules.level_3", list) == []


def test_require_names_the_missing_key(cfg: Config) -> None:
    """The error names the key, not only the path that contained it."""
    with pytest.raises(ConfigError) as caught:
        cfg.require("project.generated_paths", list)
    assert "generated_paths" in str(caught.value)


def test_require_names_the_segment_that_is_not_a_mapping(
    cfg: Config,
) -> None:
    """Walking through a scalar reports where the walk stopped."""
    with pytest.raises(ConfigError) as caught:
        cfg.require("artifacts.status_file.deeper", str)
    message = str(caught.value)
    assert "artifacts.status_file" in message
    assert "not a mapping" in message


def test_require_reports_both_expected_and_found_types(
    cfg: Config,
) -> None:
    """A type mismatch is only actionable if it names both types."""
    with pytest.raises(ConfigError) as caught:
        cfg.require("gates.test_coverage.lines", str)
    message = str(caught.value)
    assert "expected str" in message
    assert "found int" in message


def test_require_refuses_a_bool_where_an_int_was_asked_for(
    cfg: Config,
) -> None:
    """``bool`` is a subclass of ``int`` and must not pass as one.

    Without this, a threshold written ``true`` would satisfy a request
    for an int and reach a gate comparison as the number 1 -- a gate
    that appears to run and compares against the wrong number.
    """
    with pytest.raises(ConfigError) as caught:
        cfg.require("gates.strict", int)
    assert "found bool" in str(caught.value)


def test_require_returns_a_bool_when_a_bool_was_asked_for(
    cfg: Config,
) -> None:
    """The bool guard rejects the confusion, not the type itself."""
    assert cfg.require("gates.strict", bool) is True


def test_require_error_carries_its_parts_separately(cfg: Config) -> None:
    """Callers can branch on the fields without parsing the message."""
    with pytest.raises(ConfigError) as caught:
        cfg.require("project.absent", str)
    assert caught.value.path == "project.absent"
    assert "absent" in caught.value.reason


def test_the_real_config_answers_what_the_engine_will_ask(
    real_repo: pathlib.Path,
) -> None:
    """The repository's own ``config.yaml`` resolves every key so far.

    This is the test that would have caught the phase 1.3 defect: a
    document cited ``generated_paths`` and nothing verified the key
    existed. Each entry below is a key the engine already reads or is
    committed to reading, and it is added here when its consumer is.
    """
    cfg = load(real_repo)
    assert cfg.require("artifacts.status_file", str)
    assert cfg.require("generated_paths", list)
    assert cfg.require("project.phase_skip_rules", dict)
    assert cfg.require("gates.test_coverage.lines", int) > 0
