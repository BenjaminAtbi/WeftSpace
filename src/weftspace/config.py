"""Runtime configuration.

Config is intentionally dependency-free and derived from environment variables so
that each stateless task can be run identically by hand or by a scheduler. A local
``.env`` file (gitignored) is loaded if present; real environment variables win.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

# Project root = two levels up from this file (src/weftspace/config.py -> repo root).
PROJECT_ROOT = Path(__file__).resolve().parents[2]


def _load_dotenv(path: Path) -> None:
    """Minimal .env loader: KEY=VALUE lines, no external dependency.

    Existing environment variables take precedence over .env values.
    """
    if not path.exists():
        return
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key = key.strip()
        if key and key not in os.environ:
            os.environ[key] = value.strip().strip('"').strip("'")


@dataclass(frozen=True)
class Config:
    """Resolved settings for a task run."""

    library_root: Path | None
    work_dir: Path
    log_level: str

    @classmethod
    def load(cls) -> Config:
        _load_dotenv(PROJECT_ROOT / ".env")
        library = os.environ.get("WEFTSPACE_LIBRARY_ROOT") or None
        work = os.environ.get("WEFTSPACE_WORK_DIR") or str(PROJECT_ROOT / "data")
        return cls(
            library_root=Path(library) if library else None,
            work_dir=Path(work),
            log_level=os.environ.get("WEFTSPACE_LOG_LEVEL", "INFO").upper(),
        )
