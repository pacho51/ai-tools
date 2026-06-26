import typer

app = typer.Typer(
    add_completion=False,
    help="AI developer toolkit — small, composable CLI tools for AI-assisted development.",
)


@app.callback()
def main() -> None:
    """AI developer toolkit. Run a subcommand, e.g. `ai-tools repo2md .`."""
