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
                    rel,
                    None,
                    note=f"skipped: {size} bytes exceeds --max-bytes {max_bytes}",
                )
            )
            continue
        if filesystem.is_binary(file):
            entries.append(
                markdown.FileEntry(rel, None, note=f"binary file, {size} bytes")
            )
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
        f"{rendered}/{len(entries)} files included, "
        f"~{tokens.estimate_tokens(document)} tokens",
        err=True,
    )
