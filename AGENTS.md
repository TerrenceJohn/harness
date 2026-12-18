# AGENTS.md — Engineering Conventions

This document defines the engineering conventions and guardrails for contributing to **Harness**.

## Git & Branching Workflow

- **Never commit directly to `main`.** All changes must go through a dedicated branch.
- **Branch naming:** Use descriptive prefixes matching the type of work:
  - `chore/*` — scaffolding, dependencies, tooling, CI maintenance
  - `feat/*` — new evaluators, CLI commands, reporters, or adapters
  - `fix/*` — bug fixes
  - `test/*` — test coverage additions or mock improvements
  - `docs/*` — documentation, PRDs, and ADRs
- **Commit messages:** Follow [Conventional Commits](https://www.conventionalcommits.org/) (e.g., `feat: add YAML dataset loader`, `fix: handle timeout in Gemini client`, `chore: configure ruff rules`).

## Python & Code Style

- **Python 3.11+** is required.
- **Type hints:** Add explicit type annotations to all function and method signatures (parameters and return types).
- **Schema validation:** Validate all structured LLM JSON outputs using **Pydantic v2** (`pydantic>=2.0`).
- **Separation of concerns:** Keep evaluation datasets (`datasets/*.yaml`) strictly separated from application and evaluation logic (`src/harness/`). Never hardcode test prompts or expected payloads inside `src/harness/`.

## Configuration & Secrets

- Load all secrets and runtime configuration from environment variables (e.g., `GEMINI_API_KEY`, `GEMINI_MODEL`, `REQUEST_TIMEOUT_SECONDS`).
- **Never hardcode API keys or credentials** in source files, datasets, tests, or documentation.
- Keep `.env` untracked (listed in `.gitignore`) and maintain `.env.example` as the template.

## Testing & Verification

- **Offline test suite:** Keep `tests/` completely offline using mocks/fakes. No live LLM API calls are permitted in unit tests or CI.
- **Verification gates:** Before committing or opening a pull request, verify all changes pass:
  ```bash
  ruff check .
  pytest
  ```
