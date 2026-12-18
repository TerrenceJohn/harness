# Harness

**Harness** is a lightweight, CLI-first Python LLM evaluation and prompt-security testing suite. It automates JSON schema validation, latency tracking, and prompt-injection/guardrail checks against LLM endpoints—starting with the Google AI Studio Gemini API Free Tier—so prompt or model changes can be verified before reaching users.

## The Problem It Solves

Prompt edits, model upgrades, and system-instruction tweaks can silently break structured JSON outputs, degrade response latency, or expose guardrail weaknesses. Manual spot-checking does not scale and is easy to skip. Harness treats prompt and model evaluation like automated software testing: declarative test cases in YAML, strict schema contracts in Pydantic v2, repeatable security checks, and machine-readable CI reports.

## Planned Architecture & Repository Layout

```text
harness/
├── .github/workflows/      # GitHub Actions CI pipelines
├── datasets/               # Declarative YAML evaluation & security test suites
├── docs/
│   ├── PRD.md              # Product Requirements Document (MVP scope)
│   └── adr/                # Architecture Decision Records
├── src/
│   └── harness/            # Core CLI, dataset loader, evaluators, client adapters, reporters
├── tests/                  # Offline pytest suite (mocked LLM responses)
├── .env.example            # Environment variable template
├── .gitignore
├── AGENTS.md               # Engineering conventions
└── README.md
```

## Tech Stack

- **Language:** Python 3.11+
- **Validation:** Pydantic v2
- **Testing:** `pytest` (offline with mocks)
- **Linting & Formatting:** `ruff`
- **Datasets:** YAML (`datasets/*.yaml`)
- **Initial LLM Provider:** Google AI Studio Gemini API (Free Tier)
- **CI:** GitHub Actions

## Setup (Placeholder)

> Setup packaging (`pyproject.toml`) and CLI entrypoints will be added in upcoming milestones.

1. Create and activate a Python 3.11+ virtual environment:
   ```bash
   python -m venv .venv
   # Windows PowerShell:
   .venv\Scripts\Activate.ps1
   # macOS/Linux:
   source .venv/bin/activate
   ```
2. Copy `.env.example` to `.env` and populate your API key:
   ```bash
   cp .env.example .env
   ```
3. Install dependencies (to be defined in `pyproject.toml`).

## Usage (Placeholder)

> CLI commands will be documented here once implemented.

Planned workflow:
- Run evaluations against a YAML dataset and output a JSON report to `reports/`.
- Run offline checks in development and CI:
  ```bash
  ruff check .
  pytest
  ```
