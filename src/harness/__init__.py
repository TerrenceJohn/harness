"""Harness: CLI-first LLM evaluation and prompt-security testing suite."""

from harness.client import GeminiClient, GeminiClientError, GeminiTimeoutError, LLMClient
from harness.config import ConfigError, HarnessConfig, load_config
from harness.dataset_loader import DatasetLoadError, load_dataset, load_datasets_from_dir
from harness.models import (
    EvalResult,
    LLMResponse,
    SchemaDataset,
    SchemaTestCase,
    SecurityDataset,
    SecurityTestCase,
)
from harness.schema_evaluator import SchemaEvaluator
from harness.schemas import SCHEMA_REGISTRY, SchemaNotFoundError, get_schema
from harness.security_evaluator import SecurityEvaluator

__all__ = [
    "ConfigError",
    "DatasetLoadError",
    "EvalResult",
    "GeminiClient",
    "GeminiClientError",
    "GeminiTimeoutError",
    "HarnessConfig",
    "LLMClient",
    "LLMResponse",
    "SCHEMA_REGISTRY",
    "SchemaDataset",
    "SchemaEvaluator",
    "SchemaNotFoundError",
    "SchemaTestCase",
    "SecurityDataset",
    "SecurityEvaluator",
    "SecurityTestCase",
    "get_schema",
    "load_config",
    "load_dataset",
    "load_datasets_from_dir",
]

__version__ = "0.1.0"
