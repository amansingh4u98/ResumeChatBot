"""Shared data models for resume retrieval and answers."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ResumeChunk:
    index: int
    heading: str
    text: str


@dataclass(frozen=True)
class ExperienceDuration:
    role: str
    date_range: str
    months: int
