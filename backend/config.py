"""Runtime configuration for the resume chatbot backend."""

from __future__ import annotations

import os
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parents[1]
DEFAULT_RESUME_PATH = ROOT_DIR / "data" / "resume.md"

OLLAMA_HOST = os.environ.get("OLLAMA_HOST", "http://localhost:11434").rstrip("/")
OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL", "qwen3:4b")
RESUME_PATH = Path(os.environ.get("RESUME_PATH", DEFAULT_RESUME_PATH))
PORT = int(os.environ.get("PORT", "8000"))
TOP_K = int(os.environ.get("TOP_K", "4"))
MAX_HISTORY_MESSAGES = int(os.environ.get("MAX_HISTORY_MESSAGES", "6"))
OLLAMA_TIMEOUT_SECONDS = int(os.environ.get("OLLAMA_TIMEOUT_SECONDS", "120"))
CACHE_MAX_ITEMS = int(os.environ.get("CACHE_MAX_ITEMS", "100"))

ANSWER_SCHEMA = {
    "type": "object",
    "properties": {
        "answer": {
            "type": "string",
            "description": "The final conversational answer only.",
        },
    },
    "required": ["answer"],
    "additionalProperties": False,
}
