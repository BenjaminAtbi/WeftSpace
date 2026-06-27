"""Example stateless task: scan the configured library and report audio file counts.

Serves as the template for real tasks. Run with:

    weftspace example_scan
"""

from __future__ import annotations

import logging
from collections import Counter

from weftspace.config import Config

log = logging.getLogger(__name__)

AUDIO_SUFFIXES = {".wav", ".flac", ".mp3", ".m4a", ".aac", ".ogg", ".opus"}


def main(argv: list[str]) -> int:
    config = Config.load()
    root = config.library_root
    if root is None or not root.exists():
        log.error("WEFTSPACE_LIBRARY_ROOT is not set or does not exist: %s", root)
        return 1

    counts: Counter[str] = Counter()
    for path in root.rglob("*"):
        if path.is_file() and path.suffix.lower() in AUDIO_SUFFIXES:
            counts[path.suffix.lower()] += 1

    total = sum(counts.values())
    log.info("Scanned %s; found %d audio files.", root, total)
    for suffix, n in sorted(counts.items()):
        print(f"{suffix:>6}  {n}")
    return 0
