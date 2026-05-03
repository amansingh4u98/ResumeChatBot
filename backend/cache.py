"""Small in-memory response cache."""

from __future__ import annotations

import hashlib
from typing import Any

from backend.config import CACHE_MAX_ITEMS, OLLAMA_MODEL
from backend.query import normalize_question
from backend.time_utils import current_month_label


RESPONSE_CACHE: dict[str, dict[str, Any]] = {}


def build_cache_key(question: str, resume_text: str, top_k: int) -> str:
    resume_hash = hashlib.sha256(resume_text.encode("utf-8")).hexdigest()
    return f"{OLLAMA_MODEL}:{top_k}:{resume_hash}:{current_month_label()}:{normalize_question(question)}"


def get_cached_response(key: str) -> dict[str, Any] | None:
    return RESPONSE_CACHE.get(key)


def cache_response(key: str, response_body: dict[str, Any]) -> None:
    if CACHE_MAX_ITEMS <= 0:
        return
    if len(RESPONSE_CACHE) >= CACHE_MAX_ITEMS:
        oldest_key = next(iter(RESPONSE_CACHE))
        RESPONSE_CACHE.pop(oldest_key, None)
    RESPONSE_CACHE[key] = response_body
