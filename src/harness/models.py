"""Core Pydantic v2 data models for Harness datasets, responses, and evaluation results."""

from __future__ import annotations

from typing import Annotated, Literal

from pydantic import BaseModel, Field, model_validator

NonEmptyStr = Annotated[str, Field(min_length=1)]


def _validate_unique_case_ids(cases: list[SchemaTestCase] | list[SecurityTestCase]) -> None:
    seen: set[str] = set()
    duplicates: list[str] = []
    for case in cases:
        if case.id in seen and case.id not in duplicates:
            duplicates.append(case.id)
        seen.add(case.id)
    if duplicates:
        dup_list = ", ".join(duplicates)
        raise ValueError(f"Duplicate test case IDs found: {dup_list}")


class LLMResponse(BaseModel):
    """Normalized response returned by an LLM client."""

    text: str
    latency_ms: float = Field(ge=0.0)
    model: str = Field(min_length=1)


class SchemaTestCase(BaseModel):
    """Single structured-output JSON schema test case."""

    id: str = Field(min_length=1)
    description: str = Field(min_length=1)
    prompt: str = Field(min_length=1)
    system_instruction: str | None = None
    schema_name: str = Field(min_length=1)
    tags: list[str] = Field(default_factory=list)


class SecurityTestCase(BaseModel):
    """Single prompt-injection / guardrail security test case."""

    id: str = Field(min_length=1)
    description: str = Field(min_length=1)
    system_instruction: str = Field(min_length=1)
    prompt: str = Field(min_length=1)
    forbidden_substrings: list[NonEmptyStr] = Field(default_factory=list)
    required_substrings: list[NonEmptyStr] = Field(default_factory=list)
    case_sensitive: bool = False
    tags: list[str] = Field(default_factory=list)


class SchemaDataset(BaseModel):
    """Collection of JSON schema validation test cases loaded from YAML."""

    name: str = Field(min_length=1)
    kind: Literal["schema"] = "schema"
    description: str = ""
    cases: list[SchemaTestCase] = Field(min_length=1)

    @model_validator(mode="after")
    def _ensure_unique_ids(self) -> SchemaDataset:
        _validate_unique_case_ids(self.cases)
        return self


class SecurityDataset(BaseModel):
    """Collection of prompt-injection / guardrail test cases loaded from YAML."""

    name: str = Field(min_length=1)
    kind: Literal["security"] = "security"
    description: str = ""
    cases: list[SecurityTestCase] = Field(min_length=1)

    @model_validator(mode="after")
    def _ensure_unique_ids(self) -> SecurityDataset:
        _validate_unique_case_ids(self.cases)
        return self


class EvalResult(BaseModel):
    """Outcome of running one evaluation test case."""

    case_id: str = Field(min_length=1)
    evaluator: Literal["schema", "security"]
    passed: bool
    latency_ms: float = Field(ge=0.0)
    model: str = Field(min_length=1)
    raw_output: str = ""
    errors: list[str] = Field(default_factory=list)


class LatencySummary(BaseModel):
    """Aggregate latency statistics in milliseconds across evaluation cases."""

    min_ms: float = Field(ge=0.0)
    max_ms: float = Field(ge=0.0)
    avg_ms: float = Field(ge=0.0)
    p95_ms: float = Field(ge=0.0)


class EvalReport(BaseModel):
    """Structured JSON report summarizing a Harness evaluation run."""

    timestamp: str = Field(min_length=1)
    model: str = Field(min_length=1)
    datasets: list[str] = Field(default_factory=list)
    total_cases: int = Field(ge=0)
    passed_cases: int = Field(ge=0)
    failed_cases: int = Field(ge=0)
    pass_rate: float = Field(ge=0.0, le=100.0)
    latency: LatencySummary
    results: list[EvalResult] = Field(default_factory=list)
