"""Deterministic answers for education questions."""

from __future__ import annotations

from backend.experience import candidate_name_from_chunks
from backend.models import ResumeChunk
from backend.query import is_education_question


def _education_chunks(chunks: list[ResumeChunk]) -> list[ResumeChunk]:
    return [
        chunk
        for chunk in chunks
        if " > education > " in chunk.heading.lower()
        or chunk.heading.lower().startswith("education >")
    ]


def _education_details(chunk: ResumeChunk) -> tuple[str, str, str]:
    school = chunk.heading.split(" > ")[-1]
    degree = ""
    completed = ""

    for line in chunk.text.splitlines():
        stripped = line.strip()
        if not stripped.startswith("- "):
            continue

        value = stripped[2:].strip()
        if value.lower().startswith("completed:"):
            completed = value.split(":", 1)[1].strip()
        elif not degree:
            degree = value

    return school, degree, completed


def answer_education_question(question: str, chunks: list[ResumeChunk]) -> str | None:
    if not is_education_question(question):
        return None

    entries = [_education_details(chunk) for chunk in _education_chunks(chunks)]
    entries = [entry for entry in entries if entry[0]]
    if not entries:
        return None

    candidate_name = candidate_name_from_chunks(chunks)
    if len(entries) == 1:
        school, degree, completed = entries[0]
        if degree and completed:
            return f"{candidate_name} went to {school}, where they completed {degree} in {completed}."
        if degree:
            return f"{candidate_name} went to {school}, where they studied {degree}."
        if completed:
            return f"{candidate_name} went to {school}, completing their education in {completed}."
        return f"{candidate_name} went to {school}."

    schools = "; ".join(
        f"{school} ({degree})" if degree else school for school, degree, _ in entries
    )
    return f"{candidate_name}'s education history lists: {schools}."
