"""Stateless task: download a static ffmpeg + ffprobe into the project.

Idempotent — does nothing if the binaries are already vendored, unless --force.

    weftspace setup_ffmpeg [--force]
"""

from __future__ import annotations

import logging
import subprocess

from weftspace import ffmpeg

log = logging.getLogger(__name__)


def main(argv: list[str]) -> int:
    force = "--force" in argv
    bin_dir = ffmpeg.ensure(force=force)

    exe = ffmpeg.ffmpeg_exe()
    if exe is None:
        log.error("ffmpeg not found after bootstrap (expected in %s)", bin_dir)
        return 1

    # Print the resolved version as a sanity check.
    result = subprocess.run(
        [str(exe), "-version"], capture_output=True, text=True, check=False
    )
    print(result.stdout.splitlines()[0] if result.stdout else "(no version output)")
    print(f"ffmpeg:  {ffmpeg.ffmpeg_exe()}")
    print(f"ffprobe: {ffmpeg.ffprobe_exe()}")
    return 0
