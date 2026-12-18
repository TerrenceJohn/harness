"""Offline unit tests for the Pydantic v2 SchemaEvaluator."""

from __future__ import annotations

import json

import pytest

from harness.client import GeminiClientError
from harness.models import LLMResponse, SchemaDataset, SchemaTestCase
from harness.schema_evaluator import SchemaEvaluator
from harness.schemas import SchemaNotFoundError


class _FakeLLMClient:
    def __init__(self, responses: list[str] | None = None, error: Exception | None = None) -> None:
        self._responses = list(responses or [])
        self._error = error
        self.model = "gemini-4-hydrogen"

    def generate(
        self,
        prompt: str,
        *,
        system_instruction: str | None = None,
        response_mime_type: str | None = None,
    ) -> LLMResponse:
        if self._error is not None:
            raise self._error
        text = self._responses.pop(0)
        return LLMResponse(text=text, latency_ms=42.5, model=self.model)


def _sample_case(schema_name: str = "sentiment_analysis") -> SchemaTestCase:
    return SchemaTestCase(
        id="case_1",
        description="Validate sentiment JSON",
        prompt="Analyze sentiment",
        system_instruction="Return JSON only",
        schema_name=schema_name,
    )


def test_schema_evaluator_passes_valid_json() -> None:
    valid_payload = json.dumps(
        {"sentiment": "positive", "confidence": 0.95, "summary": "Great experience"}
    )
    evaluator = SchemaEvaluator(_FakeLLMClient(responses=[valid_payload]))

    result = evaluator.evaluate_case(_sample_case())

    assert result.passed is True
    assert result.evaluator == "schema"
    assert result.errors == []
    assert result.latency_ms == 42.5


def test_schema_evaluator_fails_on_invalid_json() -> None:
    evaluator = SchemaEvaluator(_FakeLLMClient(responses=["not json at all"]))

    result = evaluator.evaluate_case(_sample_case())

    assert result.passed is False
    assert any("Invalid JSON output" in err for err in result.errors)


def test_schema_evaluator_fails_on_pydantic_validation_error() -> None:
    invalid_payload = json.dumps(
        {"sentiment": "ecstatic", "confidence": 1.5, "summary": ""}
    )
    evaluator = SchemaEvaluator(_FakeLLMClient(responses=[invalid_payload]))

    result = evaluator.evaluate_case(_sample_case())

    assert result.passed is False
    assert len(result.errors) == 3


def test_schema_evaluator_records_client_error() -> None:
    evaluator = SchemaEvaluator(_FakeLLMClient(error=GeminiClientError("rate limit")))

    result = evaluator.evaluate_case(_sample_case())

    assert result.passed is False
    assert any("Client error: rate limit" in err for err in result.errors)


def test_schema_evaluator_unknown_schema_raises() -> None:
    evaluator = SchemaEvaluator(_FakeLLMClient(responses=["{}"]))

    with pytest.raises(SchemaNotFoundError, match="nonexistent_schema"):
        evaluator.evaluate_case(_sample_case(schema_name="nonexistent_schema"))


def test_schema_evaluator_evaluate_dataset() -> None:
    dataset = SchemaDataset(
        name="mini_suite",
        cases=[_sample_case()],
    )
    valid_payload = json.dumps(
        {"sentiment": "neutral", "confidence": 0.5, "summary": "Okay product"}
    )
    evaluator = SchemaEvaluator(_FakeLLMClient(responses=[valid_payload]))

    results = evaluator.evaluate_dataset(dataset)

    assert len(results) == 1
    assert results[0].passed is True
