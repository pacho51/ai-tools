from __future__ import annotations

import subprocess
from pathlib import Path


def repo_root(start: Path) -> Path | None:
    """Return the git repository root containing `start`, or None."""
    try:
        result = subprocess.run(
            ["git", "rev-parse", "--show-toplevel"],
            cwd=str(start),
            capture_output=True,
            text=True,
            check=False,
        )
    except OSError:
        return None
    if result.returncode != 0:
        return None
    path = result.stdout.strip()
    return Path(path) if path else None
