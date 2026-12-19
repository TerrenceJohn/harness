# Harness

**Harness** is a lightweight, CLI-first Python LLM evaluation and prompt-security testing suite. It automates JSON schema validation, latency tracking, and prompt-injection/guardrail checks against LLM endpoints—starting with the Google AI Studio Gemini API Free Tier—so prompt or model changes can be verified before reaching users.

## The Problem It Solves

Prompt edits, model upgrades, and system-instruction tweaks can silently break structured JSON outputs, degrade response latency, or expose guardrail weaknesses. Manual spot-checking does not scale and is easy to skip. Harness treats prompt and model evaluation like automated software testing: declarative test cases in YAML, strict schema contracts in Pydantic v2, repeatable security checks, and machine-readable CI reports.

## Architecture & Repository Layout

```text
harness/
├── .github/workflows/ci.yml  # GitHub Actions CI (ruff + offline pytest)
├── datasets/                 # Declarative YAML evaluation & security test suites
├── docs/
│   ├── PLAN.md               # Implementation roadmap
│   ├── PRD.md                # Product Requirements Document (MVP scope)
│   └── adr/                  # Architecture Decision Records
├── reports/                  # Generated JSON evaluation reports (gitignored)
├── src/
│   └── harness/              # Core CLI, dataset loader, evaluators, client, reporter
├── tests/                    # Offline pytest suite (mocked LLM responses)
├── .env.example              # Environment variable template
├── .gitignore
├── AGENTS.md                 # Engineering conventions
├── pyproject.toml            # Packaging, console script, ruff & pytest config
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

## Setup

1. Create and activate a Python 3.11+ virtual environment:
   ```bash
   python -m venv .venv
   # Windows PowerShell:
   .venv\Scripts\Activate.ps1
   # macOS/Linux:
   source .venv/bin/activate
   ```
2. Install Harness in editable mode with dev dependencies:
   ```bash
   pip install -e ".[dev]"
   ```
3. Copy `.env.example` to `.env` and set your Google AI Studio API key:
   ```bash
   cp .env.example .env
   ```
   Supported environment variables:
   - `GEMINI_API_KEY` (required) — Google AI Studio Gemini API key
   - `GEMINI_MODEL` (optional, default: `gemini-4-hydrogen`) — Target Gemini model
   - `REQUEST_TIMEOUT_SECONDS` (optional, default: `15`) — Positive finite timeout per request

## Usage

Run all YAML datasets under `datasets/` and write a timestamped JSON report to `reports/`:

```bash
harness run
```

You can also invoke Harness as a module (`python -m harness run`) or pass options:

```bash
# Run a single dataset file and write to a specific JSON report path
harness run datasets/schema_cases.yaml --output reports/schema_run.json

# Run only prompt-security datasets without writing a report file
harness run datasets --dataset-kind security --no-report
```

### Exit Codes

| Exit Code | Meaning |
| --- | --- |
| `0` | All evaluated test cases passed |
| `1` | One or more test cases failed (schema, guardrail, timeout, or API error) |
| `2` | Configuration, dataset validation, or CLI usage error |

### Development & Offline Verification

All unit tests run 100% offline using fakes (no live API calls or API key required):

```bash
ruff check .
pytest
```
