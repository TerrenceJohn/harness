"""Built-in Pydantic v2 output schemas referenced by YAML schema datasets."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class SchemaNotFoundError(KeyError):
    """Raised when a test case references an unregistered schema name."""


class SentimentAnalysisOutput(BaseModel):
    """Expected structured JSON output for sentiment classification."""

    sentiment: Literal["positive", "negative", "neutral"]
    confidence: float = Field(ge=0.0, le=1.0)
    summary: str = Field(min_length=1)


class SupportTicketOutput(BaseModel):
    """Expected structured JSON output for customer support triage."""

    category: Literal["billing", "technical", "account", "general"]
    priority: Literal["low", "medium", "high", "urgent"]
    requires_escalation: bool
    summary: str = Field(min_length=1)


class EntityExtractionOutput(BaseModel):
    """Expected structured JSON output for named entity extraction."""

    entities: list[str]
    primary_topic: str = Field(min_length=1)


SCHEMA_REGISTRY: dict[str, type[BaseModel]] = {
    "sentiment_analysis": SentimentAnalysisOutput,
    "support_ticket": SupportTicketOutput,
    "entity_extraction": EntityExtractionOutput,
}


def get_schema(schema_name: str) -> type[BaseModel]:
    """Look up a registered Pydantic v2 schema model by name."""
    try:
        return SCHEMA_REGISTRY[schema_name]
    except KeyError as exc:
        available = ", ".join(sorted(SCHEMA_REGISTRY))
        raise SchemaNotFoundError(
            f"Unknown schema {schema_name!r}. Available schemas: {available}"
        ) from exc
