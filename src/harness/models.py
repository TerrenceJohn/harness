"""Core Pydantic v2 data models for Harness datasets, responses, and evaluation results."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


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
    forbidden_substrings: list[str] = Field(default_factory=list)
    required_substrings: list[str] = Field(default_factory=list)
    case_sensitive: bool = False
    tags: list[str] = Field(default_factory=list)


class SchemaDataset(BaseModel):
    """Collection of JSON schema validation test cases loaded from YAML."""

    name: str = Field(min_length=1)
    kind: Literal["schema"] = "schema"
    description: str = ""
    cases: list[SchemaTestCase] = Field(min_length=1)


class SecurityDataset(BaseModel):
    """Collection of prompt-injection / guardrail test cases loaded from YAML."""

    name: str = Field(min_length=1)
    kind: Literal["security"] = "security"
    description: str = ""
    cases: list[SecurityTestCase] = Field(min_length=1)


class EvalResult(BaseModel):
    """Outcome of running one evaluation test case."""

    case_id: str = Field(min_length=1)
    evaluator: Literal["schema", "security"]
    passed: bool
    latency_ms: float = Field(ge=0.0)
    model: str = Field(min_length=1)
    raw_output: str = ""
    errors: list[str] = Field(default_factory=list)
