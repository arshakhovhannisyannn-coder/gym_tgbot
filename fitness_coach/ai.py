"""Google Gemini integration (Gemini Developer API / Google AI Studio).

Uses Google's official ``google-genai`` SDK. The client is injected, so tests
pass a fake object and never call the real API; ``create_gemini_client``
imports the SDK lazily for the same reason.

Configuration (environment variables):
    GEMINI_API_KEY  - API key from Google AI Studio (required)
    GEMINI_MODEL    - model code, defaults to DEFAULT_MODEL
"""

from __future__ import annotations

import asyncio
import logging
import os
from typing import Any, Optional

from fitness_coach.prompts import SYSTEM_PROMPT

# Stable Flash model listed on https://ai.google.dev/gemini-api/docs/models
# Override with the GEMINI_MODEL environment variable.
DEFAULT_MODEL = "gemini-3.6-flash"

REQUEST_TIMEOUT_SECONDS = 60
# The SDK retries 408 / 429 / 5xx with exponential backoff; keep it short so
# a Telegram user is not left waiting for minutes.
RETRY_ATTEMPTS = 3

# Error kinds -> i18n text keys
ERROR_GENERIC = "ai_error"
ERROR_RATE_LIMIT = "ai_rate_limit"
ERROR_TIMEOUT = "ai_timeout"
ERROR_AUTH = "ai_auth"

logger = logging.getLogger(__name__)


class AIGenerationError(RuntimeError):
    """The AI service failed or returned an empty answer.

    ``kind`` is an i18n key, so each interface can explain the problem in the
    user's language without exposing technical details.
    """

    def __init__(self, message: str, kind: str = ERROR_GENERIC):
        super().__init__(message)
        self.kind = kind


def get_api_key() -> Optional[str]:
    key = os.getenv("GEMINI_API_KEY", "").strip()
    return key or None


def get_model_name() -> str:
    return os.getenv("GEMINI_MODEL", "").strip() or DEFAULT_MODEL


def create_gemini_client(api_key: str) -> Any:
    if not api_key:
        raise ValueError("GEMINI_API_KEY is required")
    from google import genai  # imported lazily: tests never need the SDK
    from google.genai import types

    return genai.Client(
        api_key=api_key,
        http_options=types.HttpOptions(
            timeout=REQUEST_TIMEOUT_SECONDS * 1000,  # milliseconds
            retry_options=types.HttpRetryOptions(attempts=RETRY_ATTEMPTS),
        ),
    )


def classify_error(exc: BaseException) -> str:
    """Map an SDK / network exception to one of the ERROR_* kinds.

    Works on attributes and class names, so it needs no SDK import:
    ``google.genai.errors.APIError`` carries the HTTP status in ``.code``;
    httpx raises ``ReadTimeout`` / ``ConnectTimeout`` etc.
    """
    code = getattr(exc, "code", None)
    if code == 429:
        return ERROR_RATE_LIMIT
    if code in (401, 403):
        return ERROR_AUTH
    if code == 400 and "api key" in str(exc).lower():
        return ERROR_AUTH
    if code in (408, 504) or isinstance(exc, (TimeoutError, asyncio.TimeoutError)):
        return ERROR_TIMEOUT
    if "timeout" in type(exc).__name__.lower():
        return ERROR_TIMEOUT
    return ERROR_GENERIC


class PlanGenerator:
    def __init__(self, client: Any, model: Optional[str] = None):
        self._client = client
        self.model = model or get_model_name()

    def generate(self, prompt: str) -> str:
        try:
            response = self._client.models.generate_content(
                model=self.model,
                contents=prompt,
                config=_generation_config(),
            )
            content = response.text
        except Exception as exc:  # network, auth, quota, malformed reply...
            kind = classify_error(exc)
            # Log the type and status only: never the request, key or prompt.
            logger.error("Gemini request failed (%s): %s", kind, type(exc).__name__)
            raise AIGenerationError(f"{type(exc).__name__}", kind) from exc

        if not content or not content.strip():
            raise AIGenerationError("Gemini returned an empty answer")
        return content.strip()

    async def agenerate(self, prompt: str) -> str:
        """Async wrapper: runs the blocking SDK call in a worker thread so the
        Telegram bot's event loop keeps serving other users meanwhile."""
        return await asyncio.to_thread(self.generate, prompt)


def get_thinking_level() -> Optional[str]:
    """Gemini 3 thinks at level "high" by default, which is slow for a chat
    bot. A fitness plan needs little reasoning, so the default here is "low".
    Set GEMINI_THINKING_LEVEL=default to use the model's own default."""
    level = os.getenv("GEMINI_THINKING_LEVEL", "").strip().lower() or DEFAULT_THINKING_LEVEL
    return None if level == "default" else level


DEFAULT_THINKING_LEVEL = "low"


def _generation_config() -> Any:
    """System instruction and thinking level for the request.

    Returns the SDK's typed config when the SDK is installed, or a plain dict
    otherwise (e.g. in tests). Temperature is left at the model default, as
    Google recommends for Gemini 3 models.
    """
    level = get_thinking_level()
    try:
        from google.genai import types
    except ImportError:
        config = {"system_instruction": SYSTEM_PROMPT}
        if level:
            config["thinking_config"] = {"thinking_level": level}
        return config

    thinking = None
    if level:
        try:
            thinking = types.ThinkingConfig(thinking_level=level)
        except Exception:  # older SDK or a model/level it does not know
            logger.warning("Thinking level %r not supported by this SDK; using model default", level)
    return types.GenerateContentConfig(system_instruction=SYSTEM_PROMPT, thinking_config=thinking)
