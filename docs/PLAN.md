# Harness Implementation Roadmap (`PLAN.md`)

This document is the living implementation roadmap for **Harness** MVP (v1), aligned with [docs/PRD.md](PRD.md) and the engineering guardrails in [AGENTS.md](../AGENTS.md).

## Current Focus

> **Next up:** **Environment config & Gemini API client wrapper (`config.py`, `client.py`)**
>
> Implement environment-variable configuration loading (`GEMINI_API_KEY`, `GEMINI_MODEL`, `REQUEST_TIMEOUT_SECONDS`) and a mockable Google AI Studio Gemini API client wrapper in `src/harness/`.

---

## Milestones & Sprints

### Sprint 1 — Foundation & Core Evaluator

- [x] **Repo scaffold & docs (PR #1)** — Initialize directory layout, `AGENTS.md`, `README.md`, `docs/PRD.md`, `docs/adr/001-tech-stack.md`, `.env.example`, and `.gitignore`.
- [ ] **Environment config & Gemini API client wrapper (`config.py`, `client.py`)** — Load runtime settings and secrets from environment variables; wrap the Google AI Studio Gemini API Free Tier endpoint with configurable timeouts and clean error handling.
- [ ] **YAML dataset loader & Pydantic schema evaluator** — Load evaluation cases from `datasets/*.yaml` (strictly separated from `src/harness/`) and validate structured LLM JSON outputs against Pydantic v2 models.
- [ ] **Prompt-injection/guardrail dataset & evaluator** — Add adversarial/injection test cases in `datasets/*.yaml` and implement the guardrail evaluator to verify system instructions and safety constraints hold.
- [ ] **Offline mocked unit tests (`pytest`) + GitHub Actions CI (`ruff` + `pytest`)** — Build a 100% offline `tests/` suite using mocks/fakes (no live API calls) and configure `.github/workflows/` to run `ruff check .` and `pytest` on pushes and PRs.

### Sprint 2 — Reporting & Polish

- [ ] **CLI runner with clean pass/fail exit codes** — Provide a CLI entrypoint to execute dataset evaluations and return deterministic exit codes (`0` on pass, non-zero on failure) for local and CI use.
- [ ] **Latency summary & JSON report output** — Track per-case and aggregate request latency and write structured JSON evaluation reports to `reports/*.json`.
- [ ] **Documentation updates (`README.md` usage examples)** — Replace placeholder setup and usage sections in `README.md` with tested installation, configuration, and CLI usage examples.

---

## Definition of Done (DoD)

Every task above is considered complete only when all of the following gates pass:

1. **Naming & type hints:** PEP 8 and repository naming conventions followed (`snake_case` modules/YAML, `PascalCase` classes, `UPPER_SNAKE_CASE` constants/env vars), with explicit Python 3.11+ type annotations on all function and method signatures.
2. **Offline unit tests pass:** `pytest` passes completely offline using mocks/fakes (zero live LLM API calls).
3. **Linter passes:** `ruff check .` passes with zero errors.
4. **Atomic Conventional Commit on a `dev`-based branch:** Branched off `dev` as `<type>/<short-kebab-case-description>` (never committed directly to `main` or `dev`), using lowercase imperative Conventional Commits.
5. **PR reviewed before merging:** Changes are opened as a Pull Request into `dev` and reviewed before merging; `dev` is merged into `main` only after end-to-end milestone verification.
