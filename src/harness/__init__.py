"""Harness: CLI-first LLM evaluation and prompt-security testing suite."""

from harness.client import GeminiClient, GeminiClientError, GeminiTimeoutError, LLMClient
from harness.config import ConfigError, HarnessConfig, load_config
from harness.dataset_loader import DatasetLoadError, load_dataset, load_datasets_from_dir
from harness.models import (
    EvalReport,
    EvalResult,
    LatencySummary,
    LLMResponse,
    SchemaDataset,
    SchemaTestCase,
    SecurityDataset,
    SecurityTestCase,
)
from harness.reporter import (
    build_report,
    compute_latency_summary,
    default_report_path,
    format_terminal_summary,
    write_json_report,
)
from harness.schema_evaluator import SchemaEvaluator
from harness.schemas import SCHEMA_REGISTRY, SchemaNotFoundError, get_schema
from harness.security_evaluator import SecurityEvaluator

__all__ = [
    "ConfigError",
    "DatasetLoadError",
    "EvalReport",
    "EvalResult",
    "GeminiClient",
    "GeminiClientError",
    "GeminiTimeoutError",
    "HarnessConfig",
    "LLMClient",
    "LLMResponse",
    "LatencySummary",
    "SCHEMA_REGISTRY",
    "SchemaDataset",
    "SchemaEvaluator",
    "SchemaNotFoundError",
    "SchemaTestCase",
    "SecurityDataset",
    "SecurityEvaluator",
    "SecurityTestCase",
    "build_report",
    "compute_latency_summary",
    "default_report_path",
    "format_terminal_summary",
    "get_schema",
    "load_config",
    "load_dataset",
    "load_datasets_from_dir",
    "write_json_report",
]

__version__ = "0.1.0"
