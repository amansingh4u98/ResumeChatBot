"""Date helpers used by cache keys and experience calculations."""

from __future__ import annotations

from datetime import date


def current_month_label() -> str:
    return date.today().strftime("%B %Y")


def current_month_index() -> int:
    today = date.today()
    return today.year * 12 + today.month
