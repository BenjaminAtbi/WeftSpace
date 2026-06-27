# WeftSpace

Audio file management, processing, and synchronization of files and playlists across
different devices and services that operate with different formats.

## Architecture

Deliberately simple: a collection of **small, stateless tasks** that can be run by
hand or triggered by a scheduler. There is no long-running service and no shared
mutable state — each task reads its inputs (config + filesystem/services) and produces
its outputs on every invocation.

- `src/weftspace/cli.py` — dispatcher: `weftspace <task> [args...]`.
- `src/weftspace/tasks/` — one module per task, each exposing `main(argv) -> int`.
- `src/weftspace/config.py` — environment-driven config (`.env` supported, gitignored).

## Setup

```powershell
# From the project root (E:\Projects\WeftSpace)
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
Copy-Item .env.example .env   # then edit .env
```

## Usage

```powershell
.\.venv\Scripts\weftspace.exe --list
.\.venv\Scripts\weftspace.exe example_scan
```

## Development

```powershell
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe -m ruff check .
```

## Adding a task

Create `src/weftspace/tasks/<name>.py` with a `main(argv: list[str]) -> int`
function. It is auto-discovered and runnable as `weftspace <name>` — no wiring needed.
