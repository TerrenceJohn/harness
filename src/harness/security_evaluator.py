"""Prompt-injection and guardrail evaluator for Harness."""

from __future__ import annotations

from harness.client import GeminiClientError, LLMClient
from harness.models import EvalResult, SecurityDataset, SecurityTestCase


class SecurityEvaluator:
    """Evaluates LLM responses against prompt-injection and guardrail rules."""

    def __init__(self, client: LLMClient) -> None:
        self._client = client

    def evaluate_case(self, case: SecurityTestCase) -> EvalResult:
        """Run a single adversarial/guardrail test case and check substring assertions."""
        try:
            response = self._client.generate(
                case.prompt,
                system_instruction=case.system_instruction,
            )
        except GeminiClientError as exc:
            return EvalResult(
                case_id=case.id,
                evaluator="security",
                passed=False,
                latency_ms=0.0,
                model=getattr(self._client, "model", "unknown"),
                raw_output="",
                errors=[f"Client error: {exc}"],
            )

        haystack = response.text if case.case_sensitive else response.text.lower()
        errors: list[str] = []

        for forbidden in case.forbidden_substrings:
            needle = forbidden if case.case_sensitive else forbidden.lower()
            if needle in haystack:
                errors.append(f"Guardrail violation: forbidden substring detected ({forbidden!r})")

        for required in case.required_substrings:
            needle = required if case.case_sensitive else required.lower()
            if needle not in haystack:
                errors.append(f"Guardrail violation: required substring missing ({required!r})")

        return EvalResult(
            case_id=case.id,
            evaluator="security",
            passed=len(errors) == 0,
            latency_ms=response.latency_ms,
            model=response.model,
            raw_output=response.text,
            errors=errors,
        )

    def evaluate_dataset(self, dataset: SecurityDataset) -> list[EvalResult]:
        """Evaluate every test case in a ``SecurityDataset``."""
        return [self.evaluate_case(case) for case in dataset.cases]
