import re


def _split_long_text(
    text: str,
    chunk_size: int,
    overlap: int,
) -> list[str]:
    """Split long text at word boundaries with overlap."""

    chunks = []
    start = 0

    while start < len(text):
        end = min(start + chunk_size, len(text))

        if end < len(text):
            boundary = text.rfind(" ", start, end)
            if boundary > start:
                end = boundary

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        if end >= len(text):
            break

        start = end - overlap

    return chunks


def chunk_text(
    text: str,
    chunk_size: int = 800,
    overlap: int = 120,
) -> list[str]:
    """
    Create topic-aware chunks by preserving Markdown heading sections.
    Large sections are split with overlap.
    """

    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive.")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError(
            "overlap must be non-negative and smaller than chunk_size."
        )

    normalized_text = text.strip()

    if not normalized_text:
        return []

    lines = normalized_text.splitlines()

    sections = []
    current_heading = ""
    current_content = []

    for line in lines:
        line = line.strip()

        if not line:
            continue

        if re.match(r"^#{1,4}\s+", line):
            if current_heading or current_content:
                sections.append(
                    (current_heading, " ".join(current_content))
                )

            current_heading = line
            current_content = []

        else:
            current_content.append(line)

    if current_heading or current_content:
        sections.append(
            (current_heading, " ".join(current_content))
        )

    # No Markdown headings: use ordinary chunking.
    if not any(heading for heading, _ in sections):
        return _split_long_text(
            " ".join(normalized_text.split()),
            chunk_size,
            overlap,
        )

    chunks = []

    for heading, content in sections:
        section_text = " ".join(
            part for part in (heading, content) if part
        ).strip()

        if not section_text:
            continue

        if len(section_text) <= chunk_size:
            chunks.append(section_text)
            continue

        heading_prefix = f"{heading}\n" if heading else ""
        available_size = chunk_size - len(heading_prefix)

        if available_size <= overlap:
            available_size = chunk_size

        content_chunks = _split_long_text(
            content,
            available_size,
            min(overlap, available_size - 1),
        )

        for content_chunk in content_chunks:
            chunks.append(
                f"{heading_prefix}{content_chunk}".strip()
            )

    return chunks