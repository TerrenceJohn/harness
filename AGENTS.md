# AGENTS.md — Engineering Conventions

This document defines the engineering conventions and guardrails for contributing to **Harness**.

## Git & Branching Workflow (`main` & `dev`)

- **Long-lived branches:**
  - `main`: Production-ready, stable releases only. **Never commit or merge incomplete work directly into `main`.**
  - `dev`: Integration and full-system testing branch. All completed feature, fix, test, docs, and chore branches merge here first so the whole system can be tested together.
- **Feature workflow:**
  1. Always branch off from `dev` (never `main`) using `<type>/<short-kebab-case-description>`:
     - `chore/*` — scaffolding, dependencies, tooling, CI maintenance (e.g., `chore/ci-workflow`)
     - `feat/*` — new evaluators, CLI commands, reporters, or adapters (e.g., `feat/gemini-client`)
     - `fix/*` — bug fixes (e.g., `fix/schema-timeout`)
     - `test/*` — test coverage additions or mock improvements (e.g., `test/evaluator-mocks`)
     - `docs/*` — documentation, PRDs, plans, and ADRs (e.g., `docs/update-readme`)
     - `refactor/*` — code refactoring without behavior changes
     - `perf/*` — performance improvements
  2. Once a feature is complete and passes all verification checks, open a Pull Request into `dev`.
  3. Only merge `dev` into `main` once a milestone or release is fully tested end-to-end and confirmed stable.
- **Commit messages:** Follow [Conventional Commits](https://www.conventionalcommits.org/) (`feat:`, `fix:`, `docs:`, `test:`, `chore:`, `refactor:`, `perf:`) in **lowercase, imperative mood** (e.g., `feat: add pydantic schema evaluator`, `fix: handle timeout in gemini client`).

## Naming Conventions

### Python Code (PEP 8)

- **Modules, files, & packages:** `snake_case` (e.g., `client.py`, `schema_evaluator.py`)
- **Functions, methods, & variables:** `snake_case`
- **Classes & Pydantic models:** `PascalCase` (e.g., `EvalResult`, `GeminiClient`)
- **Constants & environment variables:** `UPPER_SNAKE_CASE` (e.g., `GEMINI_API_KEY`, `DEFAULT_TIMEOUT_SECONDS`)

### Non-Python Files

- **YAML datasets:** `snake_case.yaml` (e.g., `schema_cases.yaml`, `security_cases.yaml`)
- **Markdown docs & ADRs:** `kebab-case.md` with numbered prefixes for ADRs (e.g., `001-tech-stack.md`); root and standard documentation files remain uppercase (`README.md`, `AGENTS.md`, `PLAN.md`, `PRD.md`).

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
- **Verification gates:** Before committing or opening a pull request into `dev`, verify all changes pass:
  ```bash
  ruff check .
  pytest
  ```
