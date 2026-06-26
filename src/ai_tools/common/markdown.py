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
