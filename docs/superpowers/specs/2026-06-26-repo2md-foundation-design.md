# Design: Foundation + `repo2md`

Date: 2026-06-26
Status: Approved

## Goal

Turn the `ai-tools` skeleton into a working project by implementing the shared
`common` library (only the parts `repo2md` needs) and the flagship `repo2md`
command, plus tests. Bundle the audit fixes. Finish with a local editable
install so `repo2md` and `ai-tools` run in the user's terminal.

Constraints (from `ARCHITECTURE.md` + user decisions):
- **stdlib-first**: only `typer` as a runtime dependency. No `pathspec`,
  `tiktoken`, `pyperclip`, `GitPython`, or `MarkItDown` in this iteration.
- Deterministic, script-friendly output. `stdout` = data, `stderr` = noise.
- Exit 0 on success, non-zero on failure. No stack traces by default.

Out of scope (later iterations): `promptcat`, `doc2md`, `ctx`, `clipboard.py`,
nested `.gitignore` handling, JSON output mode (architecture is prepared for it).

## Module Layout

```
src/ai_tools/
  __init__.py       # __version__, no dead code
  cli.py            # umbrella Typer app: `ai-tools <command>`
  repo2md.py        # repo2md command + standalone Typer app
  common/
    __init__.py
    ignore.py       # gitignore-style matcher (pure stdlib)
    filesystem.py   # tree walk, binary detection, safe reading
    markdown.py     # render tree + files to Markdown
    tokens.py       # token estimate (chars / 4 heuristic)
    git.py          # minimal repo-root detection via subprocess
tests/
  test_ignore.py
  test_filesystem.py
  test_markdown.py
  test_repo2md.py
```

## Components

### `common/ignore.py`
Pure-stdlib gitignore-style matcher. Supported syntax (documented subset):
- comments (`#`), blank lines ignored
- negation (`!pattern`)
- directory-only (`trailing/`)
- anchored (`/leading`)
- wildcards `*`, `?`, `[...]`, and `**`
- last matching pattern wins (negation can re-include)

API:
- `IgnoreMatcher(patterns: list[str], base: Path)`
- `IgnoreMatcher.from_files(*paths)` — load `.gitignore` / `.aiignore`
- `matcher.match(rel_path: str, is_dir: bool) -> bool`
- `DEFAULT_IGNORES: list[str]` — `.git/`, `__pycache__/`, `.venv/`,
  `node_modules/`, `*.pyc`, `.DS_Store`, `dist/`, `build/`, `*.egg-info/`,
  `.pytest_cache/`
Documented limitation: only root-level `.gitignore`/`.aiignore` are read in v1
(no per-directory hierarchical ignore files).

### `common/filesystem.py`
- `walk(root: Path, matcher: IgnoreMatcher) -> Iterator[Path]` — deterministic
  (sorted), prunes ignored directories, yields files in stable order.
- `is_binary(path: Path) -> bool` — null byte in first chunk or undecodable
  UTF-8 ⇒ binary.
- `read_text(path: Path) -> str` — UTF-8 with safe error handling.
- `relpath(path, root) -> str` — POSIX-style relative path for stable output.

### `common/markdown.py`
- `render_tree(paths: list[str]) -> str` — ASCII/Unicode tree of relative paths.
- `language_for(path: str) -> str` — extension → fenced-code language hint
  (`.py`→`python`, `.ts`→`typescript`, `.md`→`markdown`, etc.; `""` fallback).
- `render_document(root_name, entries, *, include_tree) -> str` — assembles the
  full Markdown: title, optional tree, one `## relative/path` section per file
  with a fenced code block; binary/oversize files shown as a note line, not
  dumped. Renderer is the single swap point for a future `--format json`.

### `common/tokens.py`
- `estimate_tokens(text: str) -> int` — `ceil(len(text) / 4)` heuristic.
  Used for an optional summary line on stderr.

### `common/git.py`
- `repo_root(start: Path) -> Path | None` — `git rev-parse --show-toplevel`
  via subprocess; `None` if not a repo / git missing. Used only to anchor and
  to naturally skip `.git/` (also covered by DEFAULT_IGNORES).

### `repo2md.py`
CLI surface:
```
repo2md [PATH]                 # default "."
  -o, --output PATH            # write to file; default stdout
  --no-tree                    # omit the tree section
  --max-bytes INT              # skip files larger than this (default 1048576)
```
Flow:
1. Resolve `PATH`; not a directory ⇒ `Error: <path> is not a directory`,
   exit 2.
2. Build matcher = `DEFAULT_IGNORES` + root `.gitignore` + root `.aiignore`.
3. `walk()` → for each file: skip if binary or over `--max-bytes` (record as a
   note); otherwise read and collect.
4. `render_document()` → write to `-o` file or `stdout`.
5. Summary to stderr (file count, bytes, estimated tokens). Exit 0.

Error handling: command body wrapped; known errors print `Error: …` to stderr
and `raise typer.Exit(code)`. No stack traces by default.

### Entry points (`pyproject.toml`)
```
[project.scripts]
ai-tools = "ai_tools.cli:app"     # ai-tools repo2md .
repo2md  = "ai_tools.repo2md:app" # repo2md .
```
The umbrella registers the same `repo2md` function as a subcommand; the
standalone single-command Typer app gives the bare `repo2md .` UX from the
README.

## Audit Fixes (bundled)
- Fill empty `DESIGN_PRINCIPLES.md` with the project's principles.
- Replace placeholder `description` in `pyproject.toml`.
- Remove dead `main()` from `__init__.py`; add `__version__`.
- `cli.py`: drop the `hello` test command, wire `repo2md`, add trailing newline.
- Add `LICENSE` (MIT, Pavel Petrenko, 2026) — README claims MIT.
- Add `tests/` and a `dev` dependency group with `pytest`.

## Testing (TDD)
- `test_ignore.py` — comments, blank lines, negation, dir-only, anchored,
  wildcards, `**`, last-match-wins, defaults.
- `test_filesystem.py` — deterministic order, pruning ignored dirs, binary
  detection, relpath normalization.
- `test_markdown.py` — tree shape, language mapping, binary placeholder,
  document structure.
- `test_repo2md.py` — end-to-end on `tmp_path` via `typer.testing.CliRunner`:
  expected sections, exit codes, `-o` writes file, `--no-tree`, error path.

## Local Integration (final step)
After tests are green, install editable so the commands work in the user's
shell:
```
uv tool install --editable .      # or: uv pip install -e .
```
Verify `repo2md --help`, `ai-tools repo2md --help`, and a real
`repo2md .` run against this repository.
