"""Smoke tests for the scaffolding."""

from __future__ import annotations

import weftspace
from weftspace.cli import discover_tasks
from weftspace.config import Config


def test_version() -> None:
    assert weftspace.__version__


def test_config_loads_with_defaults() -> None:
    config = Config.load()
    assert config.log_level
    assert config.work_dir is not None


def test_example_task_is_discoverable() -> None:
    assert "example_scan" in discover_tasks()
