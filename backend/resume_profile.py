"""Structured profile extraction from the Markdown resume."""

from __future__ import annotations

import re
from typing import Any

from backend.experience import calculate_experience_durations, format_duration
from backend.resume_store import split_resume_into_chunks


CONTACT_LINK_KEYS = {"github", "linkedin", "portfolio", "website"}


def _normalize_heading(value: str) -> str:
    return re.sub(r"\s+", " ", value.strip()).lower()


def _split_top_level_sections(lines: list[str]) -> dict[str, list[str]]:
    sections: dict[str, list[str]] = {"intro": []}
    current_section = "intro"

    for line in lines:
        match = re.match(r"^##\s+(.+?)\s*$", line)
        if match:
            current_section = _normalize_heading(match.group(1))
            sections[current_section] = []
            continue
        sections.setdefault(current_section, []).append(line)

    return sections


def _split_subsections(lines: list[str]) -> list[tuple[str, list[str]]]:
    subsections: list[tuple[str, list[str]]] = []
    current_heading = ""
    current_lines: list[str] = []

    def flush() -> None:
        nonlocal current_lines
        if current_heading:
            subsections.append((current_heading, current_lines))
        current_lines = []

    for line in lines:
        match = re.match(r"^###\s+(.+?)\s*$", line)
        if match:
            flush()
            current_heading = match.group(1).strip()
            continue
        current_lines.append(line)

    flush()
    return subsections


def _parse_bullets(lines: list[str]) -> list[str]:
    bullets: list[str] = []
    current_parts: list[str] = []

    def flush() -> None:
        nonlocal current_parts
        if current_parts:
            bullets.append(" ".join(current_parts).strip())
        current_parts = []

    for line in lines:
        stripped = line.strip()
        if not stripped:
            continue
        if stripped.startswith("- "):
            flush()
            current_parts = [stripped[2:].strip()]
            continue
        if current_parts:
            current_parts.append(stripped)

    flush()
    return bullets


def _join_paragraphs(lines: list[str]) -> str:
    paragraphs: list[str] = []
    current_parts: list[str] = []

    for line in lines:
        stripped = line.strip()
        if not stripped:
            if current_parts:
                paragraphs.append(" ".join(current_parts))
                current_parts = []
            continue
        if stripped.startswith("#"):
            continue
        current_parts.append(stripped)

    if current_parts:
        paragraphs.append(" ".join(current_parts))

    return "\n\n".join(paragraphs).strip()


def _normalize_url(value: str) -> str:
    if re.match(r"^[a-z]+://", value, flags=re.IGNORECASE):
        return value
    return f"https://{value}"


def _parse_contact(lines: list[str]) -> tuple[dict[str, str], list[dict[str, str]]]:
    contact: dict[str, str] = {}
    links: list[dict[str, str]] = []

    for bullet in _parse_bullets(lines):
        if ":" not in bullet:
            continue
        label, value = [part.strip() for part in bullet.split(":", 1)]
        key = _normalize_heading(label).replace(" ", "")
        contact[key] = value

        if key in CONTACT_LINK_KEYS:
            links.append(
                {
                    "label": label,
                    "href": _normalize_url(value),
                }
            )

    return contact, links


def _parse_skills(lines: list[str]) -> list[dict[str, Any]]:
    skills: list[dict[str, Any]] = []

    for bullet in _parse_bullets(lines):
        if ":" not in bullet:
            continue
        label, value = [part.strip() for part in bullet.split(":", 1)]
        items = [item.strip() for item in value.split(",") if item.strip()]
        skills.append(
            {
                "label": label,
                "value": value,
                "items": items,
            }
        )

    return skills


def _parse_experience(lines: list[str]) -> list[dict[str, Any]]:
    experience: list[dict[str, Any]] = []

    for heading, body_lines in _split_subsections(lines):
        company, role = _split_company_role(heading)
        date_range = _first_plain_line(body_lines)
        highlights = _parse_bullets(body_lines)
        experience.append(
            {
                "company": company,
                "role": role,
                "range": date_range,
                "highlights": highlights,
            }
        )

    return experience


def _split_company_role(heading: str) -> tuple[str, str]:
    if " - " not in heading:
        return heading, ""
    company, role = heading.split(" - ", 1)
    return company.strip(), role.strip()


def _first_plain_line(lines: list[str]) -> str:
    for line in lines:
        stripped = line.strip()
        if stripped and not stripped.startswith("- ") and not stripped.startswith("#"):
            return stripped
    return ""


def _parse_education(lines: list[str]) -> list[dict[str, str]]:
    education: list[dict[str, str]] = []

    for school, body_lines in _split_subsections(lines):
        bullets = _parse_bullets(body_lines)
        degree = ""
        completed = ""

        for bullet in bullets:
            if bullet.lower().startswith("completed:"):
                completed = bullet.split(":", 1)[1].strip()
            elif not degree:
                degree = bullet

        education.append(
            {
                "school": school,
                "degree": degree,
                "completed": completed,
            }
        )

    return education


def _extract_initials(name: str) -> str:
    initials = "".join(part[0] for part in name.split() if part)
    return initials[:2].upper() or "RC"


def _extract_percentage_metrics(resume_text: str) -> list[dict[str, str]]:
    metrics: list[dict[str, str]] = []
    seen_values: set[str] = set()

    for bullet in _parse_bullets(resume_text.splitlines()):
        match = re.search(r"\b\d+%", bullet)
        if not match:
            continue

        value = match.group(0)
        if value in seen_values:
            continue
        seen_values.add(value)

        metrics.append(
            {
                "value": value,
                "label": _metric_label_from_bullet(bullet),
            }
        )

    return metrics


def _metric_label_from_bullet(bullet: str) -> str:
    normalized = bullet.lower()
    if "incident" in normalized:
        return "Incident reduction"
    if "deployment" in normalized:
        return "Faster deployments"
    if "memory" in normalized:
        return "Lower memory usage"
    if "faster" in normalized and "processing" in normalized:
        return "Faster data processing"
    if "throughput" in normalized:
        return "Throughput improvement"
    if "performance" in normalized:
        return "Performance improvement"
    if "efficiency" in normalized:
        return "Efficiency improvement"
    return "Resume impact"


def _compact_duration(months: int) -> str:
    years, remaining_months = divmod(months, 12)
    parts: list[str] = []
    if years:
        parts.append(f"{years} yr{'s' if years != 1 else ''}")
    if remaining_months:
        parts.append(f"{remaining_months} mo{'s' if remaining_months != 1 else ''}")
    return " ".join(parts) if parts else "0 mos"


def _build_metrics(resume_text: str) -> list[dict[str, str]]:
    chunks = split_resume_into_chunks(resume_text)
    durations = calculate_experience_durations(chunks)
    metrics: list[dict[str, str]] = []

    if durations:
        total_months = sum(duration.months for duration in durations)
        metrics.append(
            {
                "value": _compact_duration(total_months),
                "label": "Professional experience",
                "detail": format_duration(total_months),
            }
        )

    metrics.extend(_extract_percentage_metrics(resume_text))
    return metrics[:3]


def build_resume_profile(resume_text: str) -> dict[str, Any]:
    lines = resume_text.splitlines()
    sections = _split_top_level_sections(lines)

    name = ""
    headline = ""
    intro_lines = sections.get("intro", [])
    for index, line in enumerate(intro_lines):
        match = re.match(r"^#\s+(.+?)\s*$", line)
        if not match:
            continue
        name = match.group(1).strip()
        for possible_headline in intro_lines[index + 1 :]:
            stripped = possible_headline.strip()
            if stripped:
                headline = stripped
                break
        break

    contact, links = _parse_contact(sections.get("contact", []))

    return {
        "name": name,
        "firstName": name.split()[0] if name else "",
        "initials": _extract_initials(name),
        "headline": headline,
        "summary": _join_paragraphs(sections.get("summary", [])),
        "contact": contact,
        "links": links,
        "skills": _parse_skills(sections.get("technical skills", [])),
        "experience": _parse_experience(sections.get("professional experience", [])),
        "education": _parse_education(sections.get("education", [])),
        "metrics": _build_metrics(resume_text),
    }
