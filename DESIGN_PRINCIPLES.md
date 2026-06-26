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
