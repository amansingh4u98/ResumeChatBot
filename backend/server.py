"""HTTP entrypoint for the local resume chatbot backend."""

from __future__ import annotations

import json
import sys
import urllib.error
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any


if __package__ in {None, ""}:
    sys.path.append(str(Path(__file__).resolve().parents[1]))

from backend.cache import build_cache_key, cache_response, get_cached_response
from backend.config import OLLAMA_HOST, OLLAMA_MODEL, PORT, RESUME_PATH, TOP_K
from backend.education import answer_education_question
from backend.experience import (
    answer_total_experience_question,
    build_experience_date_context,
)
from backend.history import clean_history
from backend.http_utils import json_response, text_response, wants_text_response
from backend.llm import ask_ollama
from backend.query import is_total_experience_question
from backend.resume_profile import build_resume_profile
from backend.resume_store import read_resume, split_resume_into_chunks
from backend.retrieval import build_resume_context, retrieve_chunks


class ResumeChatHandler(BaseHTTPRequestHandler):
    server_version = "ResumeChatBot/0.1"

    def log_message(self, format: str, *args: Any) -> None:
        print(f"{self.address_string()} - {format % args}")

    def do_OPTIONS(self) -> None:
        self.send_response(HTTPStatus.NO_CONTENT)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self) -> None:
        resume_text = read_resume()
        chunks = split_resume_into_chunks(resume_text)

        if self.path == "/health":
            json_response(
                self,
                HTTPStatus.OK,
                {
                    "status": "ok",
                    "model": OLLAMA_MODEL,
                    "ollamaHost": OLLAMA_HOST,
                    "resumePath": str(RESUME_PATH),
                    "resumeLoaded": bool(resume_text),
                    "chunkCount": len(chunks),
                },
            )
            return

        if self.path == "/resume":
            if not resume_text:
                json_response(
                    self,
                    HTTPStatus.BAD_REQUEST,
                    {"error": f"No resume content found at {RESUME_PATH}."},
                )
                return

            json_response(self, HTTPStatus.OK, build_resume_profile(resume_text))
            return

        json_response(
            self,
            HTTPStatus.NOT_FOUND,
            {"error": "Not found. Try GET /health, GET /resume, or POST /chat."},
        )

    def do_POST(self) -> None:
        if self.path not in {"/chat", "/chat/text"}:
            json_response(
                self,
                HTTPStatus.NOT_FOUND,
                {"error": "Not found. Try POST /chat or /chat/text."},
            )
            return

        try:
            length = int(self.headers.get("Content-Length", "0"))
            raw_body = self.rfile.read(length).decode("utf-8")
            payload = json.loads(raw_body or "{}")
        except json.JSONDecodeError:
            json_response(
                self,
                HTTPStatus.BAD_REQUEST,
                {"error": "Request body must be valid JSON."},
            )
            return

        response_as_text = self.path == "/chat/text" or wants_text_response(self, payload)

        question = payload.get("message")
        if not isinstance(question, str) or not question.strip():
            json_response(
                self,
                HTTPStatus.BAD_REQUEST,
                {"error": "Expected a non-empty 'message' field."},
            )
            return

        resume_text = read_resume()
        chunks = split_resume_into_chunks(resume_text)
        if not chunks:
            json_response(
                self,
                HTTPStatus.BAD_REQUEST,
                {"error": f"No resume content found at {RESUME_PATH}."},
            )
            return

        top_k = payload.get("topK", TOP_K)
        if not isinstance(top_k, int) or top_k <= 0:
            top_k = TOP_K

        history = clean_history(payload.get("history"))
        cache_key = None
        if not history:
            cache_key = build_cache_key(question.strip(), resume_text, top_k)
            cached_response = get_cached_response(cache_key)
            if cached_response:
                if response_as_text:
                    text_response(self, HTTPStatus.OK, cached_response["answer"])
                else:
                    json_response(
                        self,
                        HTTPStatus.OK,
                        {
                            **cached_response,
                            "cached": True,
                        },
                    )
                return

        selected_chunks = retrieve_chunks(question, chunks, top_k)
        context = build_resume_context(selected_chunks)
        answer = answer_total_experience_question(question.strip(), chunks)
        if answer is None:
            answer = answer_education_question(question.strip(), chunks)

        if answer is None and is_total_experience_question(question):
            date_context = build_experience_date_context(chunks)
            if date_context:
                context = f"{context}\n\nEXPERIENCE_DATE_RANGES:\n{date_context}"

        if answer is None:
            try:
                answer = ask_ollama(question.strip(), context, history)
            except urllib.error.URLError as exc:
                json_response(
                    self,
                    HTTPStatus.BAD_GATEWAY,
                    {
                        "error": "Could not reach Ollama. Make sure Ollama is running.",
                        "detail": str(exc),
                    },
                )
                return
            except TimeoutError:
                json_response(
                    self,
                    HTTPStatus.GATEWAY_TIMEOUT,
                    {"error": "Ollama timed out while generating an answer."},
                )
                return

        response_body = {
            "answer": answer,
            "model": OLLAMA_MODEL,
            "sources": [
                {
                    "index": chunk.index,
                    "heading": chunk.heading,
                }
                for chunk in selected_chunks
            ],
            "cached": False,
        }

        if cache_key:
            cache_response(cache_key, response_body)

        if response_as_text:
            text_response(self, HTTPStatus.OK, answer)
            return

        json_response(self, HTTPStatus.OK, response_body)


def main() -> None:
    server = ThreadingHTTPServer(("127.0.0.1", PORT), ResumeChatHandler)
    print(f"Resume chatbot backend running at http://127.0.0.1:{PORT}")
    print(f"Using Ollama model: {OLLAMA_MODEL}")
    print(f"Using resume file: {RESUME_PATH}")
    server.serve_forever()


if __name__ == "__main__":
    main()
