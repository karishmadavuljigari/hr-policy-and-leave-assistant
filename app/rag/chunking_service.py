
import re
from typing import TypedDict

TARGET_WORDS = 450
OVERLAP_WORDS = 60
MINIMUM_WORDS = 20


class DocumentChunk(TypedDict):
    section: str
    content: str
    chunk_index: int


def split_long_text(
    text: str,
    target_words: int = TARGET_WORDS,
    overlap_words: int = OVERLAP_WORDS,
) -> list[str]:
    """Split long text into overlapping word-based chunks."""

    words = text.split()

    if not words:
        return []

    if target_words <= 0:
        raise ValueError("Target chunk size must be positive.")

    if overlap_words < 0 or overlap_words >= target_words:
        raise ValueError("Overlap must be non-negative and smaller than chunk size.")

    chunks = []
    start = 0

    while start < len(words):
        end = min(start + target_words, len(words))
        chunk = " ".join(words[start:end])

        if len(chunk.split()) >= MINIMUM_WORDS or not chunks:
            chunks.append(chunk)

        if end == len(words):
            break

        start = end - overlap_words

    return chunks


def extract_sections(markdown_text: str) -> list[tuple[str, str]]:
    """Extract Markdown sections while retaining their headings."""

    sections = []
    current_heading = "Introduction"
    current_lines = []

    for line in markdown_text.splitlines():
        heading_match = re.match(r"^(#{1,6})\s+(.+)$", line.strip())

        if heading_match:
            content = "\n".join(current_lines).strip()

            if content:
                sections.append((current_heading, content))

            current_heading = heading_match.group(2).strip()
            current_lines = []
        else:
            current_lines.append(line)

    content = "\n".join(current_lines).strip()

    if content:
        sections.append((current_heading, content))

    return sections


def chunk_markdown(markdown_text: str) -> list[DocumentChunk]:
    """Convert a Markdown policy into section-aware chunks."""

    if not markdown_text or not markdown_text.strip():
        raise ValueError("Policy document cannot be empty.")

    sections = extract_sections(markdown_text)
    document_chunks = []

    for section, content in sections:
        section_text = f"Section: {section}\n{content}"

        text_chunks = split_long_text(section_text)

        for chunk in text_chunks:
            document_chunks.append(
                {
                    "section": section,
                    "content": chunk,
                    "chunk_index": len(document_chunks),
                }
            )

    return document_chunks
