"""Keyword-based resume chunk retrieval."""

from __future__ import annotations

from backend.models import ResumeChunk
from backend.query import (
    expand_query_terms,
    is_education_question,
    is_total_experience_question,
    tokenize,
)


def retrieve_experience_chunks(chunks: list[ResumeChunk]) -> list[ResumeChunk]:
    experience_chunks = []
    for chunk in chunks:
        if "professional experience" in chunk.heading.lower():
            experience_chunks.append(chunk)
    return experience_chunks


def retrieve_education_chunks(chunks: list[ResumeChunk]) -> list[ResumeChunk]:
    education_chunks = []
    for chunk in chunks:
        if "education" in chunk.heading.lower():
            education_chunks.append(chunk)
    return education_chunks


def score_chunk(question: str, chunk: ResumeChunk) -> int:
    query_terms = expand_query_terms(tokenize(question))
    if not query_terms:
        return 0

    heading = chunk.heading.lower()
    text = chunk.text.lower()
    score = 0

    for term in query_terms:
        if term in heading:
            score += 4
        score += text.count(term)

    if question.lower() in text:
        score += 10

    return score


def retrieve_chunks(question: str, chunks: list[ResumeChunk], top_k: int) -> list[ResumeChunk]:
    if not chunks:
        return []

    if is_total_experience_question(question):
        experience_chunks = retrieve_experience_chunks(chunks)
        if experience_chunks:
            return experience_chunks

    if is_education_question(question):
        education_chunks = retrieve_education_chunks(chunks)
        if education_chunks:
            return education_chunks

    scored = sorted(
        ((score_chunk(question, chunk), chunk) for chunk in chunks),
        key=lambda item: (item[0], -item[1].index),
        reverse=True,
    )

    matches = [chunk for score, chunk in scored if score > 0]
    if matches:
        return matches[:top_k]

    return chunks[: min(top_k, len(chunks))]


def build_resume_context(chunks: list[ResumeChunk]) -> str:
    return "\n\n".join(
        f"[Source {chunk.index}: {chunk.heading}]\n{chunk.text}" for chunk in chunks
    )
