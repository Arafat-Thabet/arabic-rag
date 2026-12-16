from __future__ import annotations


def chunk_text(text: str, length: int = 70, overlap: int = 12) -> list[str]:
    """Split text into word chunks, measured in whitespace-delimited words."""
    if length <= 0:
        raise ValueError("length must be greater than zero")
    if overlap < 0:
        raise ValueError("overlap cannot be negative")
    if overlap >= length:
        raise ValueError("overlap must be smaller than length")

    words = text.split()
    if not words:
        return []

    step = length - overlap
    return [
        " ".join(words[start : start + length])
        for start in range(0, len(words), step)
    ]
