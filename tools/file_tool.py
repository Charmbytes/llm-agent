"""Real local file read/write tool, sandboxed to a `workspace/` directory
so the agent can never touch files outside of it."""

import os
from pathlib import Path

from langchain_core.tools import tool

WORKSPACE_DIR = Path(__file__).resolve().parent.parent / "workspace"
WORKSPACE_DIR.mkdir(exist_ok=True)


def _safe_path(filename: str) -> Path:
    """Resolve filename inside WORKSPACE_DIR, rejecting any path traversal."""
    candidate = (WORKSPACE_DIR / filename).resolve()
    if WORKSPACE_DIR not in candidate.parents and candidate != WORKSPACE_DIR:
        raise ValueError("Path escapes the workspace directory — not allowed.")
    return candidate


@tool
def write_file(filename: str, content: str) -> str:
    """Write text content to a file inside the local workspace/ folder.
    filename should be a simple name like 'summary.txt' (no path traversal)."""
    try:
        path = _safe_path(filename)
        path.write_text(content, encoding="utf-8")
        return f"Wrote {len(content)} characters to {path}"
    except Exception as e:
        return f"Error writing file: {e}"


@tool
def read_file(filename: str) -> str:
    """Read text content from a file inside the local workspace/ folder."""
    try:
        path = _safe_path(filename)
        if not path.exists():
            return f"File not found: {filename}"
        return path.read_text(encoding="utf-8")
    except Exception as e:
        return f"Error reading file: {e}"


@tool
def list_files() -> str:
    """List all files currently in the local workspace/ folder."""
    files = sorted(p.name for p in WORKSPACE_DIR.iterdir() if p.is_file())
    return "\n".join(files) if files else "workspace/ is empty."


FILE_TOOLS = [write_file, read_file, list_files]
