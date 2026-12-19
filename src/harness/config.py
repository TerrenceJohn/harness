"""Environment-based runtime configuration for Harness."""

from __future__ import annotations

import math
import os
from collections.abc import Mapping

from dotenv import load_dotenv
from pydantic import BaseModel, Field, ValidationError

DEFAULT_GEMINI_MODEL: str = "gemini-4-hydrogen"
DEFAULT_TIMEOUT_SECONDS: float = 15.0


class ConfigError(ValueError):
    """Raised when required Harness environment configuration is missing or invalid."""


class HarnessConfig(BaseModel):
    """Validated runtime settings loaded from environment variables."""

    gemini_api_key: str = Field(min_length=1)
    gemini_model: str = Field(default=DEFAULT_GEMINI_MODEL, min_length=1)
    request_timeout_seconds: float = Field(default=DEFAULT_TIMEOUT_SECONDS, gt=0)


def load_config(
    *,
    env: Mapping[str, str] | None = None,
    load_dotenv_file: bool = True,
) -> HarnessConfig:
    """Load and validate Harness configuration from environment variables.

    Args:
        env: Optional mapping to read variables from instead of ``os.environ``.
        load_dotenv_file: Whether to load a local ``.env`` file when ``env`` is None.

    Returns:
        A validated ``HarnessConfig`` instance.

    Raises:
        ConfigError: If ``GEMINI_API_KEY`` is missing or any setting is invalid.
    """
    if env is None:
        if load_dotenv_file:
            load_dotenv(override=False)
        source: Mapping[str, str] = os.environ
    else:
        source = env

    api_key = source.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise ConfigError("Missing required environment variable: GEMINI_API_KEY")

    model = source.get("GEMINI_MODEL", DEFAULT_GEMINI_MODEL).strip() or DEFAULT_GEMINI_MODEL
    raw_timeout = source.get("REQUEST_TIMEOUT_SECONDS", str(DEFAULT_TIMEOUT_SECONDS)).strip()

    try:
        timeout_seconds = float(raw_timeout)
    except ValueError as exc:
        raise ConfigError(
            f"Invalid REQUEST_TIMEOUT_SECONDS value: {raw_timeout!r} (expected a positive number)"
        ) from exc

    if not math.isfinite(timeout_seconds):
        raise ConfigError(
            f"Invalid REQUEST_TIMEOUT_SECONDS value: {raw_timeout!r} "
            "(expected a finite positive number)"
        )

    try:
        return HarnessConfig(
            gemini_api_key=api_key,
            gemini_model=model,
            request_timeout_seconds=timeout_seconds,
        )
    except ValidationError as exc:
        raise ConfigError(f"Invalid Harness configuration: {exc}") from exc
