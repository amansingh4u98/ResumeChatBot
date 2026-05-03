"""Ollama prompt construction and response parsing."""

from __future__ import annotations

import json
import re
import urllib.request

from backend.config import (
    ANSWER_SCHEMA,
    OLLAMA_HOST,
    OLLAMA_MODEL,
    OLLAMA_TIMEOUT_SECONDS,
)
from backend.time_utils import current_month_label


def strip_thinking_text(answer: str) -> str:
    cleaned = answer.strip()
    if "</think>" in cleaned.lower():
        cleaned = re.sub(r"(?is)^\s*.*?</think>\s*", "", cleaned).strip()
    return cleaned


def extract_final_answer(raw_answer: str) -> str:
    cleaned = strip_thinking_text(raw_answer)
    try:
        parsed = json.loads(cleaned)
    except json.JSONDecodeError:
        return cleaned

    if isinstance(parsed, dict) and isinstance(parsed.get("answer"), str):
        return strip_thinking_text(parsed["answer"])

    return cleaned


def ask_ollama(question: str, context: str, history: list[dict[str, str]]) -> str:
    system_prompt = (
        "You are a resume chatbot for a personal portfolio website. "
        "Answer only from the provided RESUME_CONTEXT. "
        "If the resume context does not contain the answer, say: "
        "'I do not have that information in the resume yet.' "
        "Calculating durations from date ranges in the resume context counts as answering from the resume. "
        "Answer in a natural, conversational tone. "
        "Be concise, factual, and friendly. Do not invent details. "
        "If the answer is a list, include every directly relevant item from the resume context, "
        "but phrase it as a natural sentence instead of a bare comma-separated list. "
        "For total work experience questions, calculate the duration for each company from "
        "the date ranges in EXPERIENCE_DATE_RANGES, treat Present as CURRENT_DATE, then provide "
        "the company-wise durations and the summed total. In that case, explicitly mention "
        "each company name, its date range, its calculated duration, and then the total. "
        "If EXPERIENCE_DATE_RANGES contains entries, do not say the total work experience information is missing. "
        "Use month-level arithmetic only: convert each date to (year * 12 + month number), "
        "calculate duration months as end minus start, sum the company durations, then convert "
        "months back to years and months. Do not calculate or mention days. "
        "Return only JSON matching this schema: {\"answer\": \"final answer text\"}. "
        "Do not include chain-of-thought, scratchpad reasoning, or <think> tags."
    )

    user_prompt = (
        "CURRENT_DATE:\n"
        f"{current_month_label()}\n\n"
        "RESUME_CONTEXT:\n"
        f"{context}\n\n"
        "QUESTION:\n"
        f"{question}"
    )

    messages = [{"role": "system", "content": system_prompt}]
    messages.extend(history)
    messages.append({"role": "user", "content": user_prompt})

    payload = {
        "model": OLLAMA_MODEL,
        "stream": False,
        "think": False,
        "keep_alive": "30m",
        "format": ANSWER_SCHEMA,
        "messages": messages,
        "options": {
            "temperature": 0,
            "num_ctx": 4096,
            "num_predict": 500,
        },
    }

    request = urllib.request.Request(
        f"{OLLAMA_HOST}/api/chat",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    with urllib.request.urlopen(request, timeout=OLLAMA_TIMEOUT_SECONDS) as response:
        data = json.loads(response.read().decode("utf-8"))

    message = data.get("message", {})
    answer = extract_final_answer(message.get("content", ""))
    if not answer:
        return "I do not have that information in the resume yet."
    return answer
