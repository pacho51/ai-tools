# repo2md Foundation Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build the shared `common` library (parts `repo2md` needs) and a working `repo2md` command that converts a repository into structured Markdown, with tests and a local editable install.

**Architecture:** A `typer` umbrella app (`ai-tools <command>`) plus a standalone `repo2md` console script, both calling the same command function. The command composes pure-stdlib `common/` helpers (ignore matching, filesystem walk, markdown render, token estimate, git root). Output goes to stdout (data) with summaries on stderr (noise).

**Tech Stack:** Python 3.13, `typer` (only runtime dep), `pytest` (dev), `uv`.

## Global Constraints

- Python `>=3.13`. Runtime dependency limited to `typer>=0.26.7` — **no new runtime deps** (stdlib-first). `pytest>=8.0` allowed as a `dev` dependency group only.
- Deterministic, sorted output. `stdout` = document data; `stderr` = status/summary/errors.
- Exit `0` on success, non-zero on failure. No stack traces by default — known errors print `Error: …` to stderr.
- Tests run via `uv run pytest`. Each task ends with a commit.

---

### Task 1: Project hygiene & test harness

**Files:**
- Modify: `pyproject.toml`
- Modify: `src/ai_tools/__init__.py`
- Create: `src/ai_tools/common/__init__.py`
- Modify: `src/ai_tools/cli.py`
- Modify: `DESIGN_PRINCIPLES.md`
- Create: `LICENSE`
- Create: `tests/test_package.py`

**Interfaces:**
- Produces: `ai_tools.__version__: str`; an umbrella `ai_tools.cli.app` (Typer group requiring a subcommand); empty `ai_tools.common` package.

- [ ] **Step 1: Write the failing test**

Create `tests/test_package.py`:

```python
import ai_tools


def test_version_is_exposed():
    assert isinstance(ai_tools.__version__, str)
    assert ai_tools.__version__


def test_no_dead_main_symbol():
    # The old placeholder main() must be gone; entry point is cli:app.
    assert not hasattr(ai_tools, "main")
```

- [ ] **Step 2: Run test to verify it fails**

Run: `uv run pytest tests/test_package.py -q`
Expected: FAIL — `ai_tools.__version__` missing (AttributeError) and/or `main` still present.

- [ ] **Step 3: Implement the changes**

Replace `src/ai_tools/__init__.py` with:

```python
__version__ = "0.1.0"
```

Replace `src/ai_tools/cli.py` with:

```python
import typer

app = typer.Typer(
    add_completion=False,
    help="AI developer toolkit — small, composable CLI tools for AI-assisted development.",
)


@app.callback()
def main() -> None:
    """AI developer toolkit. Run a subcommand, e.g. `ai-tools repo2md .`."""
```

Create `src/ai_tools/common/__init__.py` (empty file):

```python
```

Edit `pyproject.toml` — set the description, add a dev group and pytest config. The `[project]` block's description line becomes:

```toml
description = "Lightweight, composable CLI tools for AI-assisted software development."
```

Append these blocks to `pyproject.toml`:

```toml
[dependency-groups]
dev = ["pytest>=8.0"]

[tool.pytest.ini_options]
testpaths = ["tests"]
addopts = "-q"
```

Replace the empty `DESIGN_PRINCIPLES.md` with:

```markdown
# Design Principles

These principles govern every command in `ai-tools`.

## One job per tool
Each command solves a single, well-defined problem. Composition happens in the
shell, not inside a mega-command.

## Deterministic output
Same input → same output. Files are walked and emitted in sorted order so
diffs and AI context stay stable.

## stdout is data, stderr is noise
The primary result goes to `stdout` and nothing else. Progress, summaries, and
errors go to `stderr`. This keeps commands pipeable and AI-agent friendly.

## Predictable exit codes
`0` on success, non-zero on failure. `2` for usage/argument errors.

## Readable errors, no stack traces
Known failures print `Error: …` to `stderr`. Internals use exceptions; users
never see a traceback unless they opt in to debugging.

## Minimal dependencies
Prefer the standard library. Add a third-party dependency only when it clearly
beats a small, maintainable in-house implementation.

## Built for humans and agents
Quiet by default, scriptable, and ready for a future structured (`--format
json`) mode.
```

Create `LICENSE`:

```
MIT License

Copyright (c) 2026 Pavel Petrenko

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

- [ ] **Step 4: Sync and run tests to verify they pass**

Run: `uv sync && uv run pytest tests/test_package.py -q`
Expected: PASS (2 passed).

- [ ] **Step 5: Commit**

```bash
git add pyproject.toml src/ai_tools/__init__.py src/ai_tools/cli.py \
  src/ai_tools/common/__init__.py DESIGN_PRINCIPLES.md LICENSE tests/test_package.py
git commit -m "chore: project hygiene, test harness, license, principles"
```

---

### Task 2: `common/ignore.py` — gitignore-style matcher

**Files:**
- Create: `src/ai_tools/common/ignore.py`
- Test: `tests/test_ignore.py`

**Interfaces:**
- Produces:
  - `DEFAULT_IGNORES: list[str]`
  - `IgnoreMatcher(patterns: list[str], base: Path | None = None)` with `.match(rel_path: str, is_dir: bool = False) -> bool`
  - `build_matcher(root: Path) -> IgnoreMatcher` (DEFAULT_IGNORES + root `.gitignore` + root `.aiignore`)

- [ ] **Step 1: Write the failing test**

Create `tests/test_ignore.py`:

```python
from pathlib import Path

from ai_tools.common.ignore import DEFAULT_IGNORES, IgnoreMatcher, build_matcher


def test_comments_and_blanks_are_skipped():
    m = IgnoreMatcher(["", "  ", "# a comment", "*.log"])
    assert m.match("debug.log") is True
    assert m.match("notes.txt") is False


def test_basename_pattern_matches_at_any_depth():
    m = IgnoreMatcher(["*.pyc"])
    assert m.match("a/b/c.pyc") is True
    assert m.match("c.py") is False


def test_directory_only_pattern():
    m = IgnoreMatcher(["build/"])
    assert m.match("build", is_dir=True) is True
    assert m.match("build", is_dir=False) is False


def test_anchored_pattern():
    m = IgnoreMatcher(["/foo"])
    assert m.match("foo") is True
    assert m.match("sub/foo") is False


def test_negation_reincludes():
    m = IgnoreMatcher(["*.log", "!keep.log"])
    assert m.match("debug.log") is True
    assert m.match("keep.log") is False


def test_double_star():
    m = IgnoreMatcher(["src/**/*.py"])
    assert m.match("src/a/b/c.py") is True
    assert m.match("src/c.py") is True
    assert m.match("lib/c.py") is False


def test_question_mark():
    m = IgnoreMatcher(["a?.txt"])
    assert m.match("ab.txt") is True
    assert m.match("abc.txt") is False


def test_defaults_present():
    assert "__pycache__/" in DEFAULT_IGNORES
    assert ".git/" in DEFAULT_IGNORES


def test_build_matcher_reads_files(tmp_path: Path):
    (tmp_path / ".gitignore").write_text("*.log\n", encoding="utf-8")
    (tmp_path / ".aiignore").write_text("secret.txt\n", encoding="utf-8")
    m = build_matcher(tmp_path)
    assert m.match("x.log") is True
    assert m.match("secret.txt") is True
    assert m.match("a/__pycache__", is_dir=True) is True  # from defaults
    assert m.match("keep.py") is False
```

- [ ] **Step 2: Run test to verify it fails**

Run: `uv run pytest tests/test_ignore.py -q`
Expected: FAIL — `ModuleNotFoundError: ai_tools.common.ignore`.

- [ ] **Step 3: Write the implementation**

Create `src/ai_tools/common/ignore.py`:

```python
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
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `uv run pytest tests/test_ignore.py -q`
Expected: PASS (10 passed).

- [ ] **Step 5: Commit**

```bash
git add src/ai_tools/common/ignore.py tests/test_ignore.py
git commit -m "feat: stdlib gitignore-style ignore matcher"
```

---

### Task 3: `common/filesystem.py` — walk, binary detection, read

**Files:**
- Create: `src/ai_tools/common/filesystem.py`
- Test: `tests/test_filesystem.py`

**Interfaces:**
- Consumes: `IgnoreMatcher.match(rel_path, is_dir)` from Task 2.
- Produces:
  - `relpath(path: Path, root: Path) -> str`
  - `is_binary(path: Path) -> bool`
  - `read_text(path: Path) -> str`
  - `walk(root: Path, matcher: IgnoreMatcher) -> Iterator[Path]` (deterministic, prunes ignored dirs, skips symlinks)

- [ ] **Step 1: Write the failing test**

Create `tests/test_filesystem.py`:

```python
from pathlib import Path

from ai_tools.common import filesystem
from ai_tools.common.ignore import IgnoreMatcher


def test_relpath_is_posix(tmp_path: Path):
    f = tmp_path / "a" / "b.txt"
    f.parent.mkdir()
    f.write_text("x", encoding="utf-8")
    assert filesystem.relpath(f, tmp_path) == "a/b.txt"


def test_is_binary_detects_null_byte(tmp_path: Path):
    b = tmp_path / "bin"
    b.write_bytes(b"\x00\x01\x02")
    assert filesystem.is_binary(b) is True


def test_is_binary_false_for_text(tmp_path: Path):
    t = tmp_path / "t.txt"
    t.write_text("hello world\n", encoding="utf-8")
    assert filesystem.is_binary(t) is False


def test_read_text_roundtrip(tmp_path: Path):
    t = tmp_path / "t.txt"
    t.write_text("héllo\n", encoding="utf-8")
    assert filesystem.read_text(t) == "héllo\n"


def test_walk_is_sorted_and_prunes(tmp_path: Path):
    (tmp_path / "a.py").write_text("1", encoding="utf-8")
    (tmp_path / "z.py").write_text("1", encoding="utf-8")
    sub = tmp_path / "sub"
    sub.mkdir()
    (sub / "b.txt").write_text("1", encoding="utf-8")
    ignored = tmp_path / "skip"
    ignored.mkdir()
    (ignored / "secret.txt").write_text("1", encoding="utf-8")

    matcher = IgnoreMatcher(["skip/"])
    rels = sorted(filesystem.relpath(p, tmp_path) for p in filesystem.walk(tmp_path, matcher))
    assert rels == ["a.py", "sub/b.txt", "z.py"]
```

- [ ] **Step 2: Run test to verify it fails**

Run: `uv run pytest tests/test_filesystem.py -q`
Expected: FAIL — `ModuleNotFoundError: ai_tools.common.filesystem`.

- [ ] **Step 3: Write the implementation**

Create `src/ai_tools/common/filesystem.py`:

```python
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
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `uv run pytest tests/test_filesystem.py -q`
Expected: PASS (5 passed).

- [ ] **Step 5: Commit**

```bash
git add src/ai_tools/common/filesystem.py tests/test_filesystem.py
git commit -m "feat: deterministic filesystem walk with binary detection"
```

---

### Task 4: `common/markdown.py` — render tree + document

**Files:**
- Create: `src/ai_tools/common/markdown.py`
- Test: `tests/test_markdown.py`

**Interfaces:**
- Produces:
  - `FileEntry(path: str, content: str | None, note: str | None = None)` (dataclass)
  - `language_for(path: str) -> str`
  - `render_tree(paths: list[str]) -> str`
  - `render_document(root_name: str, entries: list[FileEntry], *, include_tree: bool = True) -> str`

- [ ] **Step 1: Write the failing test**

Create `tests/test_markdown.py`:

```python
from ai_tools.common.markdown import (
    FileEntry,
    language_for,
    render_document,
    render_tree,
)


def test_language_for_known_and_unknown():
    assert language_for("a/b.py") == "python"
    assert language_for("Dockerfile") == "dockerfile"
    assert language_for(".gitignore") == ""
    assert language_for("data.unknownext") == ""


def test_render_tree_structure():
    tree = render_tree(["a/b.py", "a/c.py", "d.py"])
    assert "a" in tree
    assert "b.py" in tree
    assert "d.py" in tree
    assert "├──" in tree or "└──" in tree


def test_render_document_includes_sections():
    entries = [
        FileEntry("a.py", "print('hi')\n"),
        FileEntry("img.png", None, note="binary file, 10 bytes"),
    ]
    doc = render_document("proj", entries)
    assert doc.startswith("# proj")
    assert "## Tree" in doc
    assert "## a.py" in doc
    assert "```python" in doc
    assert "## img.png" in doc
    assert "binary file, 10 bytes" in doc


def test_render_document_no_tree():
    doc = render_document("proj", [FileEntry("a.py", "x=1\n")], include_tree=False)
    assert "## Tree" not in doc


def test_fence_escapes_backticks_in_content():
    entries = [FileEntry("readme.md", "see ```code``` block\n")]
    doc = render_document("proj", entries)
    assert "````" in doc  # fence longer than the embedded triple backticks
```

- [ ] **Step 2: Run test to verify it fails**

Run: `uv run pytest tests/test_markdown.py -q`
Expected: FAIL — `ModuleNotFoundError: ai_tools.common.markdown`.

- [ ] **Step 3: Write the implementation**

Create `src/ai_tools/common/markdown.py`:

```python
from __future__ import annotations

from dataclasses import dataclass

_LANGUAGES: dict[str, str] = {
    ".py": "python",
    ".pyi": "python",
    ".js": "javascript",
    ".mjs": "javascript",
    ".cjs": "javascript",
    ".ts": "typescript",
    ".tsx": "tsx",
    ".jsx": "jsx",
    ".json": "json",
    ".toml": "toml",
    ".yaml": "yaml",
    ".yml": "yaml",
    ".md": "markdown",
    ".rst": "rst",
    ".sh": "bash",
    ".bash": "bash",
    ".zsh": "bash",
    ".html": "html",
    ".css": "css",
    ".scss": "scss",
    ".sql": "sql",
    ".rb": "ruby",
    ".go": "go",
    ".rs": "rust",
    ".c": "c",
    ".h": "c",
    ".cpp": "cpp",
    ".hpp": "cpp",
    ".java": "java",
    ".kt": "kotlin",
    ".swift": "swift",
    ".php": "php",
    ".xml": "xml",
    ".ini": "ini",
    ".cfg": "ini",
}

_SPECIAL_NAMES: dict[str, str] = {
    "Dockerfile": "dockerfile",
    "Makefile": "makefile",
}


@dataclass
class FileEntry:
    path: str
    content: str | None
    note: str | None = None


def language_for(path: str) -> str:
    name = path.rsplit("/", 1)[-1]
    if name in _SPECIAL_NAMES:
        return _SPECIAL_NAMES[name]
    dot = name.rfind(".")
    if dot <= 0:
        return ""
    return _LANGUAGES.get(name[dot:].lower(), "")


def render_tree(paths: list[str]) -> str:
    tree: dict = {}
    for path in sorted(paths):
        node = tree
        for part in path.split("/"):
            node = node.setdefault(part, {})

    lines: list[str] = []

    def _render(node: dict, prefix: str) -> None:
        items = sorted(node.items())
        for index, (name, child) in enumerate(items):
            last = index == len(items) - 1
            connector = "└── " if last else "├── "
            lines.append(f"{prefix}{connector}{name}")
            if child:
                extension = "    " if last else "│   "
                _render(child, prefix + extension)

    _render(tree, "")
    return "\n".join(lines)


def _fence_for(content: str) -> str:
    longest = run = 0
    for char in content:
        if char == "`":
            run += 1
            longest = max(longest, run)
        else:
            run = 0
    return "`" * max(3, longest + 1)


def render_document(
    root_name: str,
    entries: list[FileEntry],
    *,
    include_tree: bool = True,
) -> str:
    blocks: list[str] = [f"# {root_name}\n"]
    if include_tree:
        tree = render_tree([entry.path for entry in entries])
        blocks.append("## Tree\n\n```\n" + tree + "\n```\n")
    for entry in entries:
        header = f"## {entry.path}\n"
        if entry.content is None:
            blocks.append(f"{header}\n_{entry.note or 'skipped'}_\n")
            continue
        fence = _fence_for(entry.content)
        body = entry.content if entry.content.endswith("\n") else entry.content + "\n"
        blocks.append(f"{header}\n{fence}{language_for(entry.path)}\n{body}{fence}\n")
    return "\n".join(blocks).rstrip() + "\n"
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `uv run pytest tests/test_markdown.py -q`
Expected: PASS (5 passed).

- [ ] **Step 5: Commit**

```bash
git add src/ai_tools/common/markdown.py tests/test_markdown.py
git commit -m "feat: markdown tree and document renderer"
```

---

### Task 5: `common/tokens.py` — token estimate

**Files:**
- Create: `src/ai_tools/common/tokens.py`
- Test: `tests/test_tokens.py`

**Interfaces:**
- Produces: `estimate_tokens(text: str) -> int` (ceil(len/4) heuristic)

- [ ] **Step 1: Write the failing test**

Create `tests/test_tokens.py`:

```python
from ai_tools.common.tokens import estimate_tokens


def test_empty_is_zero():
    assert estimate_tokens("") == 0


def test_rounds_up():
    assert estimate_tokens("abcd") == 1
    assert estimate_tokens("abcde") == 2
```

- [ ] **Step 2: Run test to verify it fails**

Run: `uv run pytest tests/test_tokens.py -q`
Expected: FAIL — `ModuleNotFoundError: ai_tools.common.tokens`.

- [ ] **Step 3: Write the implementation**

Create `src/ai_tools/common/tokens.py`:

```python
from __future__ import annotations

import math


def estimate_tokens(text: str) -> int:
    """Rough token estimate: ~4 characters per token."""
    return math.ceil(len(text) / 4)
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `uv run pytest tests/test_tokens.py -q`
Expected: PASS (2 passed).

- [ ] **Step 5: Commit**

```bash
git add src/ai_tools/common/tokens.py tests/test_tokens.py
git commit -m "feat: token estimate heuristic"
```

---

### Task 6: `common/git.py` — repo root detection

**Files:**
- Create: `src/ai_tools/common/git.py`
- Test: `tests/test_git.py`

**Interfaces:**
- Produces: `repo_root(start: Path) -> Path | None` (via `git rev-parse --show-toplevel`; `None` if not a repo or git missing)

- [ ] **Step 1: Write the failing test**

Create `tests/test_git.py`:

```python
import subprocess
from pathlib import Path

from ai_tools.common import git


def test_repo_root_in_initialized_repo(tmp_path: Path):
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    root = git.repo_root(tmp_path)
    assert root is not None
    assert root.resolve() == tmp_path.resolve()


def test_repo_root_none_when_git_missing(tmp_path: Path, monkeypatch):
    def boom(*args, **kwargs):
        raise FileNotFoundError("git not found")

    monkeypatch.setattr(subprocess, "run", boom)
    assert git.repo_root(tmp_path) is None
```

- [ ] **Step 2: Run test to verify it fails**

Run: `uv run pytest tests/test_git.py -q`
Expected: FAIL — `ModuleNotFoundError: ai_tools.common.git`.

- [ ] **Step 3: Write the implementation**

Create `src/ai_tools/common/git.py`:

```python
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
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `uv run pytest tests/test_git.py -q`
Expected: PASS (2 passed).

- [ ] **Step 5: Commit**

```bash
git add src/ai_tools/common/git.py tests/test_git.py
git commit -m "feat: git repo-root detection helper"
```

---

### Task 7: `repo2md` command + CLI wiring + console script

**Files:**
- Create: `src/ai_tools/repo2md.py`
- Modify: `src/ai_tools/cli.py`
- Modify: `pyproject.toml` (add `repo2md` script)
- Test: `tests/test_repo2md.py`

**Interfaces:**
- Consumes: `ignore.build_matcher`, `filesystem.walk/is_binary/read_text`, `markdown.FileEntry/render_document`, `tokens.estimate_tokens`.
- Produces: `ai_tools.repo2md.app` (standalone Typer app) and `ai_tools.repo2md.repo2md` (the command function), registered on `ai_tools.cli.app` as `repo2md`.

- [ ] **Step 1: Write the failing test**

Create `tests/test_repo2md.py`:

```python
from pathlib import Path

from typer.testing import CliRunner

from ai_tools.repo2md import app

runner = CliRunner()


def _make_repo(tmp_path: Path) -> Path:
    (tmp_path / "a.py").write_text("print('hi')\n", encoding="utf-8")
    sub = tmp_path / "sub"
    sub.mkdir()
    (sub / "b.txt").write_text("hello\n", encoding="utf-8")
    (tmp_path / "img.bin").write_bytes(b"\x00\x01\x02")
    # Pattern and filename are chosen so neither leaks into the rendered
    # .gitignore section (the pattern "*.secret" never contains "data.secret").
    (tmp_path / ".gitignore").write_text("*.secret\n", encoding="utf-8")
    (tmp_path / "data.secret").write_text("TOPSECRET\n", encoding="utf-8")
    return tmp_path


def test_basic_render(tmp_path: Path):
    repo = _make_repo(tmp_path)
    result = runner.invoke(app, [str(repo)])
    assert result.exit_code == 0
    assert "## a.py" in result.output
    assert "## sub/b.txt" in result.output
    assert "```python" in result.output
    # binary listed but content not dumped
    assert "## img.bin" in result.output
    assert "binary file" in result.output
    # gitignored file excluded entirely (name and content absent)
    assert "data.secret" not in result.output
    assert "TOPSECRET" not in result.output


def test_no_tree(tmp_path: Path):
    repo = _make_repo(tmp_path)
    result = runner.invoke(app, [str(repo), "--no-tree"])
    assert result.exit_code == 0
    assert "## Tree" not in result.output


def test_output_file(tmp_path: Path):
    repo = _make_repo(tmp_path)
    out = tmp_path / "out.md"
    result = runner.invoke(app, [str(repo), "-o", str(out)])
    assert result.exit_code == 0
    text = out.read_text(encoding="utf-8")
    assert text.startswith("# ")
    assert "## a.py" in text


def test_not_a_directory(tmp_path: Path):
    missing = tmp_path / "nope"
    result = runner.invoke(app, [str(missing)])
    assert result.exit_code == 2
    assert "Error" in result.output


def test_max_bytes_skips_large(tmp_path: Path):
    big = tmp_path / "big.py"
    big.write_text("x = 1\n" * 1000, encoding="utf-8")
    result = runner.invoke(app, [str(tmp_path), "--max-bytes", "10"])
    assert result.exit_code == 0
    assert "## big.py" in result.output
    assert "exceeds --max-bytes" in result.output
```

- [ ] **Step 2: Run test to verify it fails**

Run: `uv run pytest tests/test_repo2md.py -q`
Expected: FAIL — `ModuleNotFoundError: ai_tools.repo2md`.

- [ ] **Step 3: Write the implementation**

Create `src/ai_tools/repo2md.py`:

```python
from pathlib import Path
from typing import Optional

import typer

from ai_tools.common import filesystem, markdown, tokens
from ai_tools.common.ignore import build_matcher

DEFAULT_MAX_BYTES = 1_048_576

app = typer.Typer(
    add_completion=False,
    help="Convert a repository into a structured Markdown document.",
)


@app.command()
def repo2md(
    path: Path = typer.Argument(Path("."), help="Directory to convert."),
    output: Optional[Path] = typer.Option(
        None, "-o", "--output", help="Write to a file instead of stdout."
    ),
    no_tree: bool = typer.Option(False, "--no-tree", help="Omit the file tree section."),
    max_bytes: int = typer.Option(
        DEFAULT_MAX_BYTES, "--max-bytes", help="Skip files larger than this many bytes."
    ),
) -> None:
    """Render PATH as a single structured Markdown document."""
    root = path.resolve()
    if not root.is_dir():
        typer.echo(f"Error: {path} is not a directory", err=True)
        raise typer.Exit(2)

    matcher = build_matcher(root)
    files = sorted(
        filesystem.walk(root, matcher),
        key=lambda p: p.relative_to(root).as_posix(),
    )

    entries: list[markdown.FileEntry] = []
    for file in files:
        rel = file.relative_to(root).as_posix()
        size = file.stat().st_size
        if size > max_bytes:
            entries.append(
                markdown.FileEntry(
                    rel, None, note=f"skipped: {size} bytes exceeds --max-bytes {max_bytes}"
                )
            )
            continue
        if filesystem.is_binary(file):
            entries.append(markdown.FileEntry(rel, None, note=f"binary file, {size} bytes"))
            continue
        entries.append(markdown.FileEntry(rel, filesystem.read_text(file)))

    document = markdown.render_document(root.name, entries, include_tree=not no_tree)

    if output is not None:
        output.write_text(document, encoding="utf-8")
        typer.echo(f"Wrote {output}", err=True)
    else:
        typer.echo(document, nl=False)

    rendered = sum(1 for entry in entries if entry.content is not None)
    typer.echo(
        f"{rendered}/{len(entries)} files included, ~{tokens.estimate_tokens(document)} tokens",
        err=True,
    )
```

Replace `src/ai_tools/cli.py` with:

```python
import typer

from ai_tools.repo2md import repo2md as repo2md_command

app = typer.Typer(
    add_completion=False,
    help="AI developer toolkit — small, composable CLI tools for AI-assisted development.",
)


@app.callback()
def main() -> None:
    """AI developer toolkit. Run a subcommand, e.g. `ai-tools repo2md .`."""


app.command(name="repo2md")(repo2md_command)
```

In `pyproject.toml`, change the `[project.scripts]` block to:

```toml
[project.scripts]
ai-tools = "ai_tools.cli:app"
repo2md = "ai_tools.repo2md:app"
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `uv run pytest tests/test_repo2md.py -q`
Expected: PASS (5 passed).

- [ ] **Step 5: Run the full suite**

Run: `uv run pytest -q`
Expected: PASS (all tests, ~26 passed).

- [ ] **Step 6: Commit**

```bash
git add src/ai_tools/repo2md.py src/ai_tools/cli.py pyproject.toml tests/test_repo2md.py
git commit -m "feat: repo2md command with umbrella and standalone entry points"
```

---

### Task 8: Local integration & verification

**Files:**
- Modify: `README.md` (installation note)

**Interfaces:** none (delivery task).

- [ ] **Step 1: Confirm the full suite is green**

Run: `uv run pytest -q`
Expected: PASS (all tests).

- [ ] **Step 2: Smoke-test the commands inside the project venv**

Run: `uv run repo2md --help`
Expected: help text for `repo2md` (Arguments: PATH; Options: -o/--output, --no-tree, --max-bytes).

Run: `uv run ai-tools repo2md --no-tree src/ai_tools/common | head -40`
Expected: a Markdown document with `# common`, `## filesystem.py`, fenced `python` blocks, and a summary line on stderr.

- [ ] **Step 3: Install editable so the commands are on PATH**

Run: `uv tool install --editable .`
Expected: uv reports installed executables `ai-tools` and `repo2md`.

Verify resolution and run:

Run: `repo2md --help && ai-tools repo2md --help`
Expected: both print help (exit 0). If the shell can't find them, run `uv tool update-shell` and reopen the terminal.

- [ ] **Step 4: Update the README install note**

In `README.md`, replace the `Installation (coming soon)` section body so it reads:

```markdown
Installation

Editable (development):

uv tool install --editable .

Then `repo2md .` and `ai-tools repo2md .` are available on your PATH.
```

- [ ] **Step 5: Commit**

```bash
git add README.md
git commit -m "docs: document editable install"
```

- [ ] **Step 6: Final verification on this repo**

Run: `repo2md --no-tree . -o /tmp/ai-tools-context.md && wc -l /tmp/ai-tools-context.md`
Expected: a file is written, summary on stderr, exit 0.
```
