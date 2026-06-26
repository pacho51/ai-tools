from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

from ai_tools.common.ignore import IgnoreMatcher

_BINARY_CHUNK = 8192


def relpath(path: Path, root: Path) -> str:
    return path.relative_to(root).as_posix()


def is_binary(path: Path) -> bool:
    try:
        with path.open("rb") as handle:
            chunk = handle.read(_BINARY_CHUNK)
    except OSError:
        return True
    if b"\x00" in chunk:
        return True
    try:
        chunk.decode("utf-8")
    except UnicodeDecodeError:
        return True
    return False


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace")


def walk(root: Path, matcher: IgnoreMatcher) -> Iterator[Path]:
    root = root.resolve()
    yield from _walk(root, root, matcher)


def _walk(current: Path, root: Path, matcher: IgnoreMatcher) -> Iterator[Path]:
    try:
        entries = sorted(current.iterdir(), key=lambda p: p.name)
    except OSError:
        return
    dirs: list[Path] = []
    files: list[Path] = []
    for entry in entries:
        if entry.is_symlink():
            continue
        if entry.is_dir():
            dirs.append(entry)
        elif entry.is_file():
            files.append(entry)
    for file in files:
        if not matcher.match(file.relative_to(root).as_posix(), is_dir=False):
            yield file
    for directory in dirs:
        if matcher.match(directory.relative_to(root).as_posix(), is_dir=True):
            continue
        yield from _walk(directory, root, matcher)
