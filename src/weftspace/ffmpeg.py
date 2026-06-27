"""Vendored ffmpeg/ffprobe resolution and bootstrap download.

The project keeps its own static ffmpeg + ffprobe under ``vendor/ffmpeg/bin/``
(gitignored) so audio processing does not depend on a machine-wide install.
Resolution prefers the vendored binaries and falls back to PATH if present, so
the code keeps working even on a machine that already has ffmpeg installed.
"""

from __future__ import annotations

import logging
import os
import shutil
import tempfile
import urllib.request
import zipfile
from pathlib import Path

from weftspace.config import PROJECT_ROOT

log = logging.getLogger(__name__)

VENDOR_FFMPEG_DIR = PROJECT_ROOT / "vendor" / "ffmpeg" / "bin"

# BtbN static Windows build, stable "latest" autobuild URL. Single-file exes
# (no shared DLLs), so vendoring is just two binaries.
_WIN64_GPL_URL = (
    "https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/"
    "ffmpeg-master-latest-win64-gpl.zip"
)


def _exe_name(name: str) -> str:
    return f"{name}.exe" if os.name == "nt" else name


def vendored_path(name: str) -> Path:
    """Expected path of a vendored binary (whether or not it exists yet)."""
    return VENDOR_FFMPEG_DIR / _exe_name(name)


def resolve(name: str) -> Path | None:
    """Resolve a binary, preferring the vendored copy, then PATH."""
    vendored = vendored_path(name)
    if vendored.exists():
        return vendored
    found = shutil.which(name)
    return Path(found) if found else None


def ffmpeg_exe() -> Path | None:
    return resolve("ffmpeg")


def ffprobe_exe() -> Path | None:
    return resolve("ffprobe")


def ffmpeg_location() -> str | None:
    """Directory to pass as yt-dlp's ``ffmpeg_location`` option, or None."""
    if vendored_path("ffmpeg").exists():
        return str(VENDOR_FFMPEG_DIR)
    exe = ffmpeg_exe()
    return str(exe.parent) if exe else None


def is_installed() -> bool:
    return vendored_path("ffmpeg").exists() and vendored_path("ffprobe").exists()


def _report_progress(block_num: int, block_size: int, total_size: int) -> None:
    if total_size <= 0:
        return
    done = min(block_num * block_size, total_size)
    decile = (done * 10 // total_size) * 10
    # Log each 10% boundary at most once.
    if decile != _report_progress.last and (decile > _report_progress.last or done == total_size):
        _report_progress.last = decile
        log.info("Downloading ffmpeg... %d%% (%d/%d MiB)", decile, done >> 20, total_size >> 20)


_report_progress.last = -1  # type: ignore[attr-defined]


def ensure(force: bool = False) -> Path:
    """Ensure vendored ffmpeg + ffprobe exist, downloading them if needed.

    Returns the vendored ``bin`` directory. Raises on unsupported platforms or
    download/extraction failure.
    """
    if is_installed() and not force:
        log.info("ffmpeg already vendored at %s", VENDOR_FFMPEG_DIR)
        return VENDOR_FFMPEG_DIR

    if os.name != "nt":
        raise RuntimeError(
            "Automated ffmpeg bootstrap currently supports Windows only. "
            "Install ffmpeg via your package manager on this platform."
        )

    VENDOR_FFMPEG_DIR.mkdir(parents=True, exist_ok=True)
    wanted = {_exe_name("ffmpeg"), _exe_name("ffprobe")}

    with tempfile.TemporaryDirectory() as td:
        archive = Path(td) / "ffmpeg.zip"
        log.info("Fetching %s", _WIN64_GPL_URL)
        urllib.request.urlretrieve(_WIN64_GPL_URL, archive, _report_progress)

        extracted: set[str] = set()
        with zipfile.ZipFile(archive) as zf:
            for member in zf.namelist():
                base = member.rsplit("/", 1)[-1]
                if base in wanted and "/bin/" in member:
                    target = VENDOR_FFMPEG_DIR / base
                    with zf.open(member) as src, open(target, "wb") as dst:
                        shutil.copyfileobj(src, dst)
                    extracted.add(base)

    missing = wanted - extracted
    if missing:
        raise RuntimeError(f"Bootstrap archive did not contain: {', '.join(sorted(missing))}")

    log.info("Vendored ffmpeg + ffprobe to %s", VENDOR_FFMPEG_DIR)
    return VENDOR_FFMPEG_DIR
