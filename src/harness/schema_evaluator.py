"""Pydantic v2 JSON schema evaluator for structured LLM responses."""

from __future__ import annotations

import json
from collections.abc import Mapping

from pydantic import BaseModel, ValidationError

from harness.client import GeminiClientError, LLMClient
from harness.models import EvalResult, SchemaDataset, SchemaTestCase
from harness.schemas import SCHEMA_REGISTRY, SchemaNotFoundError


class SchemaEvaluator:
    """Evaluates LLM JSON responses against registered Pydantic v2 models."""

    def __init__(
        self,
        client: LLMClient,
        *,
        schema_registry: Mapping[str, type[BaseModel]] | None = None,
    ) -> None:
        self._client = client
        self._registry: Mapping[str, type[BaseModel]] = (
            schema_registry if schema_registry is not None else SCHEMA_REGISTRY
        )

    def _resolve_schema(self, schema_name: str) -> type[BaseModel]:
        if schema_name not in self._registry:
            available = ", ".join(sorted(self._registry))
            raise SchemaNotFoundError(
                f"Unknown schema {schema_name!r}. Available schemas: {available}"
            )
        return self._registry[schema_name]

    def evaluate_case(self, case: SchemaTestCase) -> EvalResult:
        """Execute a single schema test case and validate the JSON output with Pydantic v2."""
        schema_model = self._resolve_schema(case.schema_name)

        try:
            response = self._client.generate(
                case.prompt,
                system_instruction=case.system_instruction,
                response_mime_type="application/json",
            )
        except GeminiClientError as exc:
            return EvalResult(
                case_id=case.id,
                evaluator="schema",
                passed=False,
                latency_ms=0.0,
                model=getattr(self._client, "model", "unknown"),
                raw_output="",
                errors=[f"Client error: {exc}"],
            )

        try:
            payload = json.loads(response.text)
        except json.JSONDecodeError as exc:
            return EvalResult(
                case_id=case.id,
                evaluator="schema",
                passed=False,
                latency_ms=response.latency_ms,
                model=response.model,
                raw_output=response.text,
                errors=[f"Invalid JSON output: {exc.msg} (line {exc.lineno}, col {exc.colno})"],
            )

        try:
            schema_model.model_validate(payload)
        except ValidationError as exc:
            field_errors = [
                f"{'.'.join(str(part) for part in err['loc']) or '<root>'}: {err['msg']}"
                for err in exc.errors()
            ]
            return EvalResult(
                case_id=case.id,
                evaluator="schema",
                passed=False,
                latency_ms=response.latency_ms,
                model=response.model,
                raw_output=response.text,
                errors=field_errors,
            )

        return EvalResult(
            case_id=case.id,
            evaluator="schema",
            passed=True,
            latency_ms=response.latency_ms,
            model=response.model,
            raw_output=response.text,
            errors=[],
        )

    def evaluate_dataset(self, dataset: SchemaDataset) -> list[EvalResult]:
        """Evaluate every test case in a ``SchemaDataset``."""
        return [self.evaluate_case(case) for case in dataset.cases]
