"""Groq / Llama 3.3 70B integration.

The client is injected, so tests can pass a fake object and never call the
real API. ``create_groq_client`` imports ``groq`` lazily for the same reason.
"""

from __future__ import annotations

import asyncio
import logging
from typing import Any

from fitness_coach.prompts import SYSTEM_PROMPT

MODEL = "llama-3.3-70b-versatile"
TEMPERATURE = 0.3

logger = logging.getLogger(__name__)


class AIGenerationError(RuntimeError):
    """The AI service failed or returned an empty answer."""


def create_groq_client(api_key: str) -> Any:
    if not api_key:
        raise ValueError("A Groq API key is required")
    from groq import Groq  # imported lazily: tests never need the package

    return Groq(api_key=api_key)


class PlanGenerator:
    def __init__(self, client: Any, model: str = MODEL, temperature: float = TEMPERATURE):
        self._client = client
        self.model = model
        self.temperature = temperature

    def generate(self, prompt: str) -> str:
        try:
            completion = self._client.chat.completions.create(
                model=self.model,
                temperature=self.temperature,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": prompt},
                ],
            )
            content = completion.choices[0].message.content
        except Exception as exc:  # network, auth, rate limit, malformed reply...
            logger.exception("AI request failed")
            raise AIGenerationError(str(exc)) from exc

        if not content or not content.strip():
            raise AIGenerationError("The AI returned an empty answer")
        return content.strip()

    async def agenerate(self, prompt: str) -> str:
        """Async wrapper: runs the blocking SDK call in a worker thread so the
        Telegram bot's event loop keeps serving other users meanwhile."""
        return await asyncio.to_thread(self.generate, prompt)
