"""Google Gen AI SDK adapter. Live requests are never made in demo mode."""
from __future__ import annotations

import logging
import time
from typing import Optional

import httpx
from google import genai
from google.genai import errors, types

from config import get_config

logger = logging.getLogger(__name__)


class GeminiAPIError(RuntimeError):
    """Safe user-facing API error; provider payloads are intentionally omitted."""


class GeminiAPIClient:
    def __init__(self, config=None, *, client=None, sleeper=time.sleep):
        self.config = config or get_config()
        self.config.validate()
        if self.config.demo_mode:
            raise RuntimeError("API client not available in demo mode")
        self.client = client if client is not None else genai.Client(
            api_key=self.config.api_key,
            http_options=types.HttpOptions(
                timeout=self.config.timeout * 1000,
                retry_options=types.HttpRetryOptions(attempts=1),
            ),
        )
        self._sleep = sleeper

    def close(self):
        self.client.close()

    def generate_content(self, prompt: str, temperature: float = 0.7,
                         max_tokens: Optional[int] = None, schema=None) -> str:
        if not isinstance(prompt, str) or not prompt.strip():
            raise ValueError("Prompt cannot be empty")
        kwargs = {"temperature": temperature}
        if max_tokens:
            kwargs["max_output_tokens"] = max_tokens
        if schema is not None:
            kwargs.update(response_mime_type="application/json", response_json_schema=schema)

        for attempt in range(1, self.config.max_retries + 1):
            try:
                response = self.client.models.generate_content(
                    model=self.config.model_name, contents=prompt,
                    config=types.GenerateContentConfig(**kwargs),
                )
                text = response.text
                if not isinstance(text, str) or not text.strip():
                    raise GeminiAPIError("Gemini returned no usable content. Try revising your request.")
                return text.strip()
            except errors.APIError as exc:
                code = exc.code
                if code in (400, 401, 403, 404):
                    raise GeminiAPIError(
                        f"Gemini rejected the request (HTTP {code}). Verify the API key, model name, and permissions."
                    ) from None
                if code not in (408, 429, 500, 502, 503, 504):
                    raise GeminiAPIError(f"Gemini request failed (HTTP {code}).") from None
                logger.warning("Temporary Gemini API failure (HTTP %s), attempt %s", code, attempt)
            except (httpx.TransportError, TimeoutError):
                logger.warning("Gemini network timeout, attempt %s", attempt)
            if attempt < self.config.max_retries:
                self._sleep(min(2 ** (attempt - 1), 8))
        raise GeminiAPIError("Gemini is temporarily unavailable or rate-limited. Try again later, or switch to demo mode.")
