AI Tools

A collection of lightweight CLI utilities for AI-assisted software development.

The project is designed to work seamlessly with:

- Claude Code
- OpenAI Codex
- Qwen CLI
- Gemini CLI
- Any terminal-based AI agent

The goal is simple:

Build small, fast and composable command-line tools that solve one problem well.

⸻

Philosophy

Every tool should:

- do one thing;
- be fast;
- have a stable CLI;
- produce predictable output;
- work well both for humans and AI agents.

⸻

Planned Commands

repo2md

Convert an entire repository into a structured Markdown document.

repo2md .

⸻

promptcat

Merge selected files into a single LLM context.

promptcat README.md src/

⸻

doc2md

Convert documents into Markdown using Microsoft MarkItDown.

doc2md document.pdf

⸻

ctx

Build a complete project context for LLMs.

ctx

⸻

Requirements

- Python 3.13+
- uv
- Typer

⸻

Installation

Editable (development):

uv tool install --editable .

Then `repo2md .` and `ai-tools repo2md .` are available on your PATH.

⸻

Documentation

- ARCHITECTURE.md
- ROADMAP.md

⸻

License

MIT
