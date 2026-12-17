"""Smoke tests for the repository layout.

These keep the skeleton honest until real components arrive: every module
directory must exist and explain itself with a README.
"""

from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent

MODULES = [
    "signals",
    "simulator",
    "diag",
    "bridge",
    "ui",
    "validation",
    "battery",
    "thermal",
    "infra",
]


@pytest.mark.parametrize("module", MODULES)
def test_module_has_readme(module: str) -> None:
    readme = ROOT / module / "README.md"
    assert readme.is_file(), f"{module}/ is missing a README.md"
    assert readme.read_text(encoding="utf-8").strip(), f"{module}/README.md is empty"
