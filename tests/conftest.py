"""Fixtures shared by the framework's own test suite.

Two of them are the whole reason this file exists. ``repo`` builds a
throwaway repository on disk so a check can be exercised against real
files instead of mocks -- the checks read directories, and a mock of a
directory tests the mock. ``real_repo`` points at this repository, so
the same code can also be run against the surface it actually guards.
"""

from __future__ import annotations

import importlib.util
import pathlib
import sys
from collections.abc import Callable, Iterator
from types import ModuleType
from typing import Any

import pytest

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
TOOLS = REPO_ROOT / "tools"

#: `check-docs.py` cannot be imported by name: the hyphen is not a
#: legal identifier, so `import check-docs` is a syntax error rather
#: than a missing module. It is loaded from its path instead, with
#: `tools/` on sys.path because the file imports its two companions as
#: top-level modules. Both facts disappear at ladder step 6, when the
#: file becomes `engine/doctor.py` and is imported like anything else.
_LOADED: ModuleType | None = None


def _load_check_docs() -> ModuleType:
    """Import ``tools/check-docs.py`` once, by path."""
    global _LOADED  # noqa: PLW0603
    if _LOADED is not None:
        return _LOADED
    if str(TOOLS) not in sys.path:
        sys.path.insert(0, str(TOOLS))
    spec = importlib.util.spec_from_file_location(
        "check_docs", TOOLS / "check-docs.py"
    )
    if spec is None or spec.loader is None:  # pragma: no cover
        pytest.fail("cannot load tools/check-docs.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    _LOADED = module
    return module


@pytest.fixture
def real_repo() -> pathlib.Path:
    """The PRAXIS repository this test suite lives in."""
    return REPO_ROOT


@pytest.fixture
def checks() -> Iterator[Any]:
    """The check-docs runner, restored to its own repository after.

    The module resolves its root at import time and accumulates results
    in module-level lists. Pointing those at a throwaway repository is
    the only way to exercise a failing branch without committing a
    defect, so the fixture owns both the retargeting and the cleanup.

    That this is necessary at all is the finding: `ROOT` should be a
    parameter. Step 6 turns these functions into methods on a doctor
    that takes a root, and every assertion below survives that change
    because none of them touches anything else.
    """
    module = _load_check_docs()
    saved = {
        name: getattr(module, name)
        for name in ("ROOT", "DOCS", "PRAXIS", "BENCHMARK")
    }
    module.failures.clear()
    module.reports.clear()
    yield module
    for name, value in saved.items():
        setattr(module, name, value)
    module.failures.clear()
    module.reports.clear()


def aim(module: Any, root: pathlib.Path) -> None:
    """Point the check-docs module at a different repository root."""
    module.ROOT = root
    module.DOCS = root / "docs"
    module.PRAXIS = root / "core"
    module.BENCHMARK = root / "benchmark"


@pytest.fixture
def write(tmp_path: pathlib.Path) -> Callable[[str, str], pathlib.Path]:
    """Return a helper that writes a UTF-8 file under ``tmp_path``.

    Parent directories are created, so a test can name a nested path
    in one line and keep the fixture it is really about in view.
    """

    def _write(relative: str, text: str) -> pathlib.Path:
        target = tmp_path / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
        return target

    return _write
