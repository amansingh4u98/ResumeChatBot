"""Conversation history validation."""

from __future__ import annotations

from typing import Any

from backend.config import MAX_HISTORY_MESSAGES


def clean_history(history: Any) -> list[dict[str, str]]:
    if not isinstance(history, list):
        return []

    cleaned: list[dict[str, str]] = []
    for item in history[-MAX_HISTORY_MESSAGES:]:
        if not isinstance(item, dict):
            continue
        role = item.get("role")
        content = item.get("content")
        if role not in {"user", "assistant"} or not isinstance(content, str):
            continue
        cleaned.append({"role": role, "content": content[:2000]})
    return cleaned
