from __future__ import annotations

from .arabic_text import strong_lexical_match


def passes_lexical_gate(question: str, chunk: str) -> bool:
    """Require a normalized phrase match or two distinct stemmed tokens."""
    return strong_lexical_match(question, chunk, min_tokens=2)


lexical_gate = passes_lexical_gate
