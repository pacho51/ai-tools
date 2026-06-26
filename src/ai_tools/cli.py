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
