"""Experience date extraction and deterministic duration calculation."""

from __future__ import annotations

import re

from backend.models import ExperienceDuration, ResumeChunk
from backend.query import is_total_experience_question
from backend.time_utils import current_month_index, current_month_label


DATE_RANGE_PATTERN = re.compile(
    r"\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\s+\d{4}\s*-\s*"
    r"(?:Present|(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\s+\d{4})\b",
    re.IGNORECASE,
)

MONTHS = {
    "jan": 1,
    "feb": 2,
    "mar": 3,
    "apr": 4,
    "may": 5,
    "jun": 6,
    "jul": 7,
    "aug": 8,
    "sep": 9,
    "oct": 10,
    "nov": 11,
    "dec": 12,
}


def build_experience_date_context(chunks: list[ResumeChunk]) -> str:
    lines = []
    for chunk in chunks:
        heading = chunk.heading.lower()
        if "professional experience >" not in heading:
            continue

        match = DATE_RANGE_PATTERN.search(chunk.text)
        if not match:
            continue

        role_name = chunk.heading.split(" > ")[-1]
        lines.append(f"- {role_name}: {match.group(0)}")

    return "\n".join(lines)


def month_index(month: str, year: str) -> int:
    return int(year) * 12 + MONTHS[month[:3].lower()]


def parse_month_year(value: str) -> int:
    if value.lower() == "present":
        return current_month_index()

    month, year = value.split()
    return month_index(month, year)


def format_duration(months: int) -> str:
    years, remaining_months = divmod(months, 12)
    parts = []
    if years:
        parts.append(f"{years} year{'s' if years != 1 else ''}")
    if remaining_months:
        parts.append(
            f"{remaining_months} month{'s' if remaining_months != 1 else ''}"
        )
    return " and ".join(parts) if parts else "less than a month"


def calculate_experience_durations(chunks: list[ResumeChunk]) -> list[ExperienceDuration]:
    durations: list[ExperienceDuration] = []

    for chunk in chunks:
        heading = chunk.heading.lower()
        if "professional experience >" not in heading:
            continue

        match = DATE_RANGE_PATTERN.search(chunk.text)
        if not match:
            continue

        date_range = match.group(0)
        start_text, end_text = [part.strip() for part in date_range.split("-", 1)]
        months = parse_month_year(end_text) - parse_month_year(start_text)
        if months < 0:
            continue

        durations.append(
            ExperienceDuration(
                role=chunk.heading.split(" > ")[-1],
                date_range=date_range,
                months=months,
            )
        )

    return durations


def candidate_name_from_chunks(chunks: list[ResumeChunk]) -> str:
    if not chunks:
        return "The candidate"
    return chunks[0].heading.split(" > ")[0] or "The candidate"


def answer_total_experience_question(question: str, chunks: list[ResumeChunk]) -> str | None:
    if not is_total_experience_question(question):
        return None

    durations = calculate_experience_durations(chunks)
    if not durations:
        return None

    company_parts = [
        f"{duration.role} ({duration.date_range}): {format_duration(duration.months)}"
        for duration in durations
    ]
    total_months = sum(duration.months for duration in durations)
    candidate_name = candidate_name_from_chunks(chunks)

    return (
        f"{candidate_name}'s company-wise experience is "
        f"{'; '.join(company_parts)}. "
        f"That gives {candidate_name} about {format_duration(total_months)} of total professional experience "
        f"as of {current_month_label()}."
    )
