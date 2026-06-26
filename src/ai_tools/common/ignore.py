from __future__ import annotations

import re
from pathlib import Path

DEFAULT_IGNORES: list[str] = [
    ".git/",
    "__pycache__/",
    ".venv/",
    "node_modules/",
    "*.pyc",
    ".DS_Store",
    "dist/",
    "build/",
    "*.egg-info/",
    ".pytest_cache/",
]


class _Pattern:
    """A single compiled gitignore-style pattern."""

    def __init__(self, line: str) -> None:
        self.negation = False
        self.dir_only = False
        self.anchored = False
        pattern = line
        if pattern.startswith("!"):
            self.negation = True
            pattern = pattern[1:]
        if pattern.endswith("/"):
            self.dir_only = True
            pattern = pattern[:-1]
        if pattern.startswith("/"):
            self.anchored = True
            pattern = pattern[1:]
        if "/" in pattern:
            self.anchored = True
        self.regex = re.compile(self._translate(pattern))

    @staticmethod
    def _translate(pat: str) -> str:
        i, n = 0, len(pat)
        out: list[str] = []
        while i < n:
            c = pat[i]
            if c == "*":
                if i + 1 < n and pat[i + 1] == "*":
                    i += 2
                    if i < n and pat[i] == "/":
                        out.append("(?:.*/)?")
                        i += 1
                    else:
                        out.append(".*")
                else:
                    out.append("[^/]*")
                    i += 1
            elif c == "?":
                out.append("[^/]")
                i += 1
            elif c == "[":
                j = i + 1
                if j < n and pat[j] in ("!", "^"):
                    j += 1
                if j < n and pat[j] == "]":
                    j += 1
                while j < n and pat[j] != "]":
                    j += 1
                if j >= n:
                    out.append("\\[")
                    i += 1
                else:
                    body = pat[i + 1 : j]
                    if body.startswith("!"):
                        body = "^" + body[1:]
                    out.append("[" + body + "]")
                    i = j + 1
            else:
                out.append(re.escape(c))
                i += 1
        return "".join(out)

    def matches(self, rel_path: str, is_dir: bool) -> bool:
        if self.dir_only and not is_dir:
            return False
        target = rel_path if self.anchored else rel_path.rsplit("/", 1)[-1]
        return self.regex.fullmatch(target) is not None


def _clean(lines: list[str]) -> list[str]:
    cleaned: list[str] = []
    for raw in lines:
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        cleaned.append(line)
    return cleaned


class IgnoreMatcher:
    def __init__(self, patterns: list[str], base: Path | None = None) -> None:
        self._patterns = [_Pattern(p) for p in _clean(patterns)]
        self.base = base

    def match(self, rel_path: str, is_dir: bool = False) -> bool:
        ignored = False
        for pattern in self._patterns:
            if pattern.matches(rel_path, is_dir):
                ignored = not pattern.negation
        return ignored


def build_matcher(root: Path) -> IgnoreMatcher:
    patterns = list(DEFAULT_IGNORES)
    for name in (".gitignore", ".aiignore"):
        path = root / name
        if path.is_file():
            patterns.extend(
                path.read_text(encoding="utf-8", errors="replace").splitlines()
            )
    return IgnoreMatcher(patterns, base=root)
