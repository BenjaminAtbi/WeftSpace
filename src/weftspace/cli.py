"""Command-line dispatcher.

The project is a collection of small, stateless tasks (see ``weftspace.tasks``).
This dispatcher lets any task be invoked by name, manually or from a scheduler:

    weftspace <task-name> [args...]
    weftspace --list

Each task module under ``weftspace.tasks`` exposes a ``main(argv) -> int`` callable.
"""

from __future__ import annotations

import importlib
import logging
import pkgutil
import sys
from collections.abc import Sequence

from weftspace import tasks
from weftspace.config import Config


def discover_tasks() -> dict[str, str]:
    """Return {task_name: module_path} for every module in weftspace.tasks."""
    found: dict[str, str] = {}
    for info in pkgutil.iter_modules(tasks.__path__):
        if info.name.startswith("_"):
            continue
        found[info.name] = f"{tasks.__name__}.{info.name}"
    return found


def main(argv: Sequence[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    available = discover_tasks()

    if not argv or argv[0] in {"-h", "--help", "--list"}:
        print("Usage: weftspace <task> [args...]\n\nAvailable tasks:")
        for name in sorted(available):
            print(f"  {name}")
        return 0

    name, rest = argv[0], argv[1:]
    if name not in available:
        print(f"Unknown task: {name!r}. Run 'weftspace --list' to see tasks.", file=sys.stderr)
        return 2

    config = Config.load()
    logging.basicConfig(
        level=config.log_level,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )

    module = importlib.import_module(available[name])
    return int(module.main(rest))


if __name__ == "__main__":
    raise SystemExit(main())
