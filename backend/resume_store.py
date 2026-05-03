"""Resume file loading and Markdown chunking."""

from __future__ import annotations

import re
from pathlib import Path

from backend.config import RESUME_PATH
from backend.models import ResumeChunk


def read_resume(path: Path = RESUME_PATH) -> str:
    if not path.exists():
        return ""
    return path.read_text(encoding="utf-8").strip()


def split_resume_into_chunks(resume_text: str) -> list[ResumeChunk]:
    if not resume_text:
        return []

    chunks: list[ResumeChunk] = []
    current_heading = "Resume"
    heading_stack: dict[int, str] = {}
    current_lines: list[str] = []

    def flush() -> None:
        nonlocal current_lines
        text = "\n".join(current_lines).strip()
        if text:
            chunks.append(
                ResumeChunk(
                    index=len(chunks) + 1,
                    heading=current_heading,
                    text=text,
                )
            )
        current_lines = []

    for line in resume_text.splitlines():
        heading_match = re.match(r"^\s{0,3}(#{1,6})\s+(.+?)\s*$", line)
        if heading_match:
            flush()
            heading_level = len(heading_match.group(1))
            heading_title = heading_match.group(2).strip()
            heading_stack = {
                level: title
                for level, title in heading_stack.items()
                if level < heading_level
            }
            heading_stack[heading_level] = heading_title
            current_heading = " > ".join(
                heading_stack[level] for level in sorted(heading_stack)
            )
            current_lines.append(line)
            continue
        current_lines.append(line)

    flush()
    return chunks
