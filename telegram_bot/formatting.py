"""Helpers for sending long AI answers to Telegram."""

from __future__ import annotations

import re

TELEGRAM_MESSAGE_LIMIT = 4096

_TAG_RE = re.compile(r"</?[a-zA-Z][^>]*>")


def split_message(text: str, limit: int = TELEGRAM_MESSAGE_LIMIT) -> list[str]:
    """Split text into chunks no longer than ``limit``.

    Splits on blank lines first, then on single lines, and only cuts inside a
    line when one line alone is longer than the limit.
    """
    text = text.strip()
    if len(text) <= limit:
        return [text] if text else []

    chunks: list[str] = []
    current = ""
    for line in text.split("\n"):
        while len(line) > limit:  # a single very long line
            if current:
                chunks.append(current)
                current = ""
            chunks.append(line[:limit])
            line = line[limit:]
        candidate = f"{current}\n{line}" if current else line
        if len(candidate) > limit:
            chunks.append(current)
            current = line
        else:
            current = candidate
    if current.strip():
        chunks.append(current)
    return [chunk.strip("\n") for chunk in chunks if chunk.strip()]


def strip_html(text: str) -> str:
    """Remove HTML tags; used when Telegram rejects the AI's markup."""
    return _TAG_RE.sub("", text)
