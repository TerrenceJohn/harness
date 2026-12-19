"""Google AI Studio Gemini API client wrapper for Harness."""

from __future__ import annotations

import time
from typing import Any, Protocol

from harness.config import HarnessConfig
from harness.models import LLMResponse


class GeminiClientError(RuntimeError):
    """Base error raised when a Gemini API call fails."""


class GeminiTimeoutError(GeminiClientError):
    """Raised when a Gemini API request exceeds the configured timeout."""


class LLMClient(Protocol):
    """Protocol for LLM clients used by Harness evaluators."""

    def generate(
        self,
        prompt: str,
        *,
        system_instruction: str | None = None,
        response_mime_type: str | None = None,
    ) -> LLMResponse:
        """Generate a text response for the given prompt."""


class GeminiClient:
    """Mockable wrapper around the official ``google-genai`` Interactions API."""

    def __init__(self, config: HarnessConfig, *, sdk_client: Any | None = None) -> None:
        self._config = config
        self._sdk_client = sdk_client

    @property
    def model(self) -> str:
        """Return the configured Gemini model identifier."""
        return self._config.gemini_model

    def _get_sdk_client(self) -> Any:
        if self._sdk_client is None:
            from google import genai

            self._sdk_client = genai.Client(api_key=self._config.gemini_api_key)
        return self._sdk_client

    def generate(
        self,
        prompt: str,
        *,
        system_instruction: str | None = None,
        response_mime_type: str | None = None,
    ) -> LLMResponse:
        """Send a stateless prompt to Gemini via ``interactions.create`` and measure latency."""
        sdk_client = self._get_sdk_client()
        kwargs: dict[str, Any] = {
            "model": self._config.gemini_model,
            "input": prompt,
            "store": False,
            "timeout": self._config.request_timeout_seconds,
        }
        if system_instruction is not None:
            kwargs["system_instruction"] = system_instruction
        if response_mime_type is not None:
            kwargs["response_format"] = {
                "type": "text",
                "mime_type": response_mime_type,
            }

        start = time.perf_counter()
        try:
            interaction = sdk_client.interactions.create(**kwargs)
        except TimeoutError as exc:
            raise GeminiTimeoutError(
                f"Gemini request timed out after {self._config.request_timeout_seconds}s"
            ) from exc
        except Exception as exc:
            if any(cls.__name__.endswith("TimeoutException") for cls in type(exc).__mro__):
                raise GeminiTimeoutError(
                    f"Gemini request timed out after {self._config.request_timeout_seconds}s"
                ) from exc
            raise GeminiClientError(f"Gemini API request failed: {exc}") from exc

        latency_ms = round((time.perf_counter() - start) * 1000.0, 2)
        status = getattr(interaction, "status", None)
        if status == "failed":
            errors = getattr(interaction, "errors", None)
            detail = f": {errors}" if errors else ""
            raise GeminiClientError(f"Gemini API interaction failed{detail}")

        output_text = getattr(interaction, "output_text", None)
        if output_text is None or not str(output_text).strip():
            raise GeminiClientError("Gemini API returned an empty response")

        return LLMResponse(
            text=str(output_text),
            latency_ms=latency_ms,
            model=self._config.gemini_model,
        )
