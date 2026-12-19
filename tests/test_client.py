"""Offline unit tests for the GeminiClient wrapper."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import pytest

from harness.client import GeminiClient, GeminiClientError, GeminiTimeoutError
from harness.config import HarnessConfig


@dataclass
class _FakeInteraction:
    output_text: str | None
    status: str = "completed"
    errors: list[Any] | None = None


class _FakeInteractionsResource:
    def __init__(
        self,
        response: _FakeInteraction | None = None,
        error: Exception | None = None,
    ) -> None:
        self._response = response
        self._error = error
        self.last_kwargs: dict[str, Any] = {}

    def create(self, **kwargs: Any) -> _FakeInteraction:
        self.last_kwargs = kwargs
        if self._error is not None:
            raise self._error
        assert self._response is not None
        return self._response


class _FakeSDKClient:
    def __init__(self, interactions: _FakeInteractionsResource) -> None:
        self.interactions = interactions


def _make_config() -> HarnessConfig:
    return HarnessConfig(
        gemini_api_key="fake-key",
        gemini_model="gemini-4-hydrogen",
        request_timeout_seconds=12.0,
    )


def test_gemini_client_generate_success() -> None:
    interactions = _FakeInteractionsResource(response=_FakeInteraction(output_text='{"ok": true}'))
    client = GeminiClient(_make_config(), sdk_client=_FakeSDKClient(interactions))

    result = client.generate(
        "Return JSON",
        system_instruction="Be concise",
        response_mime_type="application/json",
    )

    assert result.text == '{"ok": true}'
    assert result.model == "gemini-4-hydrogen"
    assert result.latency_ms >= 0.0
    assert interactions.last_kwargs == {
        "model": "gemini-4-hydrogen",
        "input": "Return JSON",
        "store": False,
        "timeout": 12.0,
        "system_instruction": "Be concise",
        "response_format": {
            "type": "text",
            "mime_type": "application/json",
        },
    }


def test_gemini_client_generate_timeout_raises() -> None:
    interactions = _FakeInteractionsResource(error=TimeoutError("timed out"))
    client = GeminiClient(_make_config(), sdk_client=_FakeSDKClient(interactions))

    with pytest.raises(GeminiTimeoutError, match="timed out"):
        client.generate("Hello")


def test_gemini_client_generate_sdk_error_raises() -> None:
    interactions = _FakeInteractionsResource(error=RuntimeError("500 internal error"))
    client = GeminiClient(_make_config(), sdk_client=_FakeSDKClient(interactions))

    with pytest.raises(GeminiClientError, match="500 internal error"):
        client.generate("Hello")


def test_gemini_client_generate_empty_output_raises() -> None:
    interactions = _FakeInteractionsResource(response=_FakeInteraction(output_text=None))
    client = GeminiClient(_make_config(), sdk_client=_FakeSDKClient(interactions))

    with pytest.raises(GeminiClientError, match="empty response"):
        client.generate("Hello")


def test_gemini_client_generate_blank_output_raises() -> None:
    interactions = _FakeInteractionsResource(response=_FakeInteraction(output_text="   "))
    client = GeminiClient(_make_config(), sdk_client=_FakeSDKClient(interactions))

    with pytest.raises(GeminiClientError, match="empty response"):
        client.generate("Hello")


def test_gemini_client_generate_failed_interaction_raises() -> None:
    interactions = _FakeInteractionsResource(
        response=_FakeInteraction(output_text="", status="failed", errors=["safety_block"])
    )
    client = GeminiClient(_make_config(), sdk_client=_FakeSDKClient(interactions))

    with pytest.raises(GeminiClientError, match="interaction failed"):
        client.generate("Hello")


def test_gemini_client_generate_timeout_subclass_raises() -> None:
    class _FakeTimeoutException(Exception):
        pass

    class _FakeReadTimeout(_FakeTimeoutException):
        pass

    interactions = _FakeInteractionsResource(error=_FakeReadTimeout("read timed out"))
    client = GeminiClient(_make_config(), sdk_client=_FakeSDKClient(interactions))

    with pytest.raises(GeminiTimeoutError, match="timed out"):
        client.generate("Hello")
