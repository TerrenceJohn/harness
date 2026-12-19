"""Offline unit tests for environment configuration loading."""

from __future__ import annotations

import pytest

from harness.config import (
    DEFAULT_GEMINI_MODEL,
    DEFAULT_TIMEOUT_SECONDS,
    ConfigError,
    load_config,
)


def test_load_config_defaults() -> None:
    config = load_config(env={"GEMINI_API_KEY": "test-key-123"}, load_dotenv_file=False)

    assert config.gemini_api_key == "test-key-123"
    assert config.gemini_model == DEFAULT_GEMINI_MODEL
    assert config.request_timeout_seconds == DEFAULT_TIMEOUT_SECONDS


def test_load_config_custom_values() -> None:
    config = load_config(
        env={
            "GEMINI_API_KEY": "custom-key",
            "GEMINI_MODEL": "gemini-4-neon",
            "REQUEST_TIMEOUT_SECONDS": "30.5",
        },
        load_dotenv_file=False,
    )

    assert config.gemini_api_key == "custom-key"
    assert config.gemini_model == "gemini-4-neon"
    assert config.request_timeout_seconds == 30.5


def test_load_config_missing_api_key_raises() -> None:
    with pytest.raises(ConfigError, match="GEMINI_API_KEY"):
        load_config(env={}, load_dotenv_file=False)


def test_load_config_invalid_timeout_raises() -> None:
    with pytest.raises(ConfigError, match="REQUEST_TIMEOUT_SECONDS"):
        load_config(
            env={"GEMINI_API_KEY": "test-key", "REQUEST_TIMEOUT_SECONDS": "not-a-number"},
            load_dotenv_file=False,
        )


def test_load_config_non_positive_timeout_raises() -> None:
    with pytest.raises(ConfigError, match="Invalid Harness configuration"):
        load_config(
            env={"GEMINI_API_KEY": "test-key", "REQUEST_TIMEOUT_SECONDS": "0"},
            load_dotenv_file=False,
        )


def test_load_config_non_finite_timeout_raises() -> None:
    with pytest.raises(ConfigError, match="finite positive number"):
        load_config(
            env={"GEMINI_API_KEY": "test-key", "REQUEST_TIMEOUT_SECONDS": "inf"},
            load_dotenv_file=False,
        )
