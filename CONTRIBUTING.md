# Contributing

Thanks for helping. The one rule: **everything must stay free to run.** New features may use free cloud tiers or local models, never a paid-only service.

## Setup

```bash
uv sync
uv run pytest
uv run ruff check && uv run ruff format --check
```

## Planning with OpenSpec

Anything bigger than a bug fix starts as an [OpenSpec](https://github.com/Fission-AI/OpenSpec) change:

```bash
openspec new change <name>     # or /opsx:propose in Claude Code
openspec validate <name> --strict
```

Open a pull request with the proposal first, so the approach can be agreed before code is written.

## Pull requests

- Keep them small and focused, with tests for new behaviour.
- Use [conventional commit](https://www.conventionalcommits.org/) messages (`feat:`, `fix:`, `docs:`).
- Never commit `.env`, keys, transcripts or databases.
