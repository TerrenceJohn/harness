# Product Requirements Document (PRD) — Harness MVP (v1)

## 1. Overview & Problem Statement

Teams building LLM-powered features frequently iterate on prompts, system instructions, and model versions. Without automated regression testing, these changes can introduce malformed JSON outputs, latency regressions, or prompt-injection vulnerabilities before reaching production.

**Harness** provides a lightweight, CLI-first Python evaluation and prompt-security testing suite that verifies LLM endpoints (starting with the Google AI Studio Gemini API Free Tier) against declarative test datasets in local development and CI.

## 2. MVP Goals (v1)

1. **YAML Dataset Loader**
   - Load evaluation and security test cases from `datasets/*.yaml`.
   - Validate dataset structure cleanly and keep test data strictly decoupled from `src/harness/` code.
2. **Pydantic Schema Evaluator**
   - Validate structured LLM JSON responses against **Pydantic v2** models.
   - Surface clear field-level validation errors when outputs drift from expected schemas.
3. **Prompt-Injection & Guardrail Evaluator**
   - Execute adversarial/injection test cases to verify that system instructions and safety/output guardrails hold under untrusted user input.
4. **Latency Tracking & JSON Reporting**
   - Measure per-case and aggregate request latency (with configurable timeouts via `REQUEST_TIMEOUT_SECONDS`).
   - Emit structured JSON evaluation reports (e.g., to `reports/*.json`) suitable for terminal summaries and CI artifact inspection.
5. **GitHub Actions CI**
   - Run linting (`ruff check .`) and offline unit tests (`pytest` with mocked LLM responses) on every pull request and branch push.
   - Ensure zero live API calls or secret exposure in CI unit tests.

## 3. Non-Goals / Out of Scope for v1

To keep v1 focused, fast, and maintainable, the following are explicitly **out of scope**:

- **Web UI / Dashboard:** No browser-based frontend or visual report viewer.
- **Authentication & Database:** No user accounts, multi-tenant auth, or persistent database backend.
- **Paid Cloud Hosting:** No managed cloud deployment, hosted runners, or paid infrastructure requirements.
