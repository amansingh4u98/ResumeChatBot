"""Query normalization and intent helpers."""

from __future__ import annotations

import re


STOPWORDS = {
    "a",
    "an",
    "aman",
    "and",
    "are",
    "as",
    "at",
    "be",
    "by",
    "can",
    "candidate",
    "do",
    "for",
    "from",
    "has",
    "have",
    "her",
    "his",
    "i",
    "in",
    "is",
    "it",
    "me",
    "my",
    "of",
    "on",
    "or",
    "that",
    "their",
    "them",
    "the",
    "they",
    "this",
    "too",
    "singh",
    "to",
    "was",
    "what",
    "when",
    "where",
    "who",
    "with",
    "you",
}

QUERY_SYNONYMS = {
    "career": {"experience", "professional", "employment", "work"},
    "companies": {"experience", "professional", "employment", "work"},
    "company": {"experience", "professional", "employment", "work"},
    "contact": {"email", "mail", "mobile", "number", "phone"},
    "college": {"degree", "education", "institute", "school", "university"},
    "degree": {"college", "education", "institute", "school", "university"},
    "email": {"contact", "mail"},
    "employment": {"experience", "professional", "career", "work"},
    "history": {"experience", "professional", "employment", "career"},
    "institute": {"college", "degree", "education", "school", "university"},
    "job": {"experience", "professional", "employment", "work"},
    "jobs": {"experience", "professional", "employment", "work"},
    "mail": {"contact", "email"},
    "mobile": {"contact", "number", "phone"},
    "number": {"contact", "mobile", "phone"},
    "phone": {"contact", "mobile", "number"},
    "school": {"college", "degree", "education", "institute", "university"},
    "studied": {"college", "degree", "education", "institute", "school", "university"},
    "study": {"college", "degree", "education", "institute", "school", "university"},
    "university": {"college", "degree", "education", "institute", "school"},
    "worked": {"experience", "professional", "employment", "career"},
    "work": {"experience", "professional", "employment", "career"},
}


def tokenize(text: str) -> list[str]:
    return [
        token
        for token in re.findall(r"[a-z0-9][a-z0-9+#.-]*", text.lower())
        if len(token) > 1 and token not in STOPWORDS
    ]


def expand_query_terms(terms: list[str]) -> list[str]:
    expanded = set(terms)
    for term in terms:
        expanded.update(QUERY_SYNONYMS.get(term, set()))
    return list(expanded)


def normalize_question(question: str) -> str:
    normalized = question.lower().strip()
    normalized = re.sub(r"\s+", " ", normalized)
    return normalized


def is_total_experience_question(question: str) -> bool:
    normalized = normalize_question(question)
    terms = set(expand_query_terms(tokenize(question)))
    asks_for_amount = (
        "total" in terms
        or "years" in terms
        or "year" in terms
        or "how many" in normalized
        or "how much" in normalized
    )
    asks_about_experience = bool(
        terms & {"experience", "work", "career", "employment", "professional"}
    )
    return asks_for_amount and asks_about_experience


def is_education_question(question: str) -> bool:
    terms = set(expand_query_terms(tokenize(question)))
    return bool(
        terms
        & {
            "college",
            "degree",
            "education",
            "institute",
            "school",
            "studied",
            "study",
            "university",
        }
    )
