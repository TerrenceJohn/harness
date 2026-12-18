# ADR 001: Initial Technology Stack

- **Status:** Accepted
- **Date:** 2026-12-18

## Context

Harness needs a lightweight, maintainable, CLI-first stack for evaluating LLM outputs, validating structured JSON contracts, checking prompt-injection guardrails, and running reliably in both local developer environments and CI.

## Decisions

1. **Python 3.11+**
   - Provides modern typing ergonomics (`|` union syntax, `Self`, `tomllib` in stdlib), strong ecosystem support for LLM SDKs, and fast runtime performance.
2. **Pydantic v2**
   - Industry-standard data validation in Python with high-performance Rust-backed parsing (`pydantic-core`), clear validation error reporting, and native JSON Schema support for verifying LLM structured outputs.
3. **`pytest`**
   - De facto Python testing framework with clean fixture/monkeypatch support, enabling fast, completely offline unit tests using mocked LLM responses.
4. **`ruff`**
   - Single, fast tool for both linting and formatting, reducing toolchain complexity in local workflows and CI.
5. **YAML Datasets (`datasets/*.yaml`)**
   - Human-readable, diff-friendly format for prompt test cases and adversarial inputs, keeping evaluation data strictly separated from Python logic in `src/harness/`.
6. **Google AI Studio Gemini API (Free Tier)**
   - Accessible, zero-cost starting endpoint (defaulting to `gemini-2.5-flash`) for validating real-world LLM behavior without requiring paid cloud infrastructure.
7. **GitHub Actions**
   - Native CI integration for running `ruff check .` and offline `pytest` checks on every branch and pull request.

## Consequences

- Contributors must use Python 3.11+ and annotate all function signatures with type hints.
- All LLM endpoint integrations must be mockable so `tests/` remains 100% offline in CI.
- Configuration and API keys are injected via environment variables (`.env` locally, never committed).
