Architecture

Goals

The project follows a simple rule:

Small independent CLI tools sharing one common codebase.

Every command should solve one specific problem.

⸻

High Level Structure

ai-tools/
README.md
ARCHITECTURE.md
ROADMAP.md
pyproject.toml
src/
ai_tools/
tests/

⸻

Source Layout

src/
└── ai_tools/
common/
filesystem.py
git.py
ignore.py
markdown.py
clipboard.py
tokens.py
repo2md.py
promptcat.py
doc2md.py
ctx.py

⸻

Common Library

The common package contains reusable functionality.

Examples:

- reading files;
- Git helpers;
- Markdown rendering;
- clipboard support;
- ignore file parsing;
- token counting.

Every CLI command should use these modules instead of implementing logic twice.

⸻

Command Principles

Every command must:

- return exit code 0 on success;
- return non-zero on failure;
- support –help;
- provide predictable output;
- avoid interactive prompts unless requested.

⸻

AI-first Design

Commands are designed for both:

- humans;
- AI agents.

This means:

- deterministic output;
- minimal noise;
- future JSON mode;
- script-friendly interface.

⸻

Error Handling

All commands should:

- display readable errors;
- never print stack traces by default;
- use exceptions internally.

⸻

Future Extensions

Version 2

- web2md
- img2md
- git2md
- yt2md

Version 3

- doctor
- update
- config
- cache

⸻

Dependencies

Keep dependencies minimal.

Preferred libraries:

- Typer
- Pathlib
- Rich (optional)
- GitPython (only if needed)

Avoid unnecessary frameworks.
