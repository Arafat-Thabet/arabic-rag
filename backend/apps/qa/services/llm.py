from __future__ import annotations

from collections.abc import Iterable
import os

import httpx

_DEFAULT_OLLAMA_URL = "http://127.0.0.1:11434"
_DEFAULT_OLLAMA_MODEL = "qwen2.5:3b"
_DEFAULT_LLM_API_BASE = "https://integrate.api.nvidia.com/v1"
_DEFAULT_LLM_MODEL = "nvidia/nemotron-3.5-lightning-30b-a3b"
_VALID_PROVIDERS = frozenset({"nvidia", "ollama", "retrieval_only"})
_TIMEOUT_SECONDS = 60.0


def _llm_provider() -> str:
    provider = os.getenv("SANAD_LLM_PROVIDER", "").strip().lower()
    if provider in _VALID_PROVIDERS:
        return provider
    if os.getenv("LLM_API_KEY", "").strip():
        return "nvidia"
    return "retrieval_only"


def _source_name(chunk: object) -> str:
    document = getattr(chunk, "document", None)
    for attribute in ("source_file", "original_name", "filename", "title", "name"):
        value = getattr(document, attribute, None)
        if value:
            return str(value)
    file_value = getattr(document, "file", None)
    file_name = getattr(file_value, "name", None)
    return str(file_name) if file_name else "unknown"


def _build_prompt(question: str, chunks: list[object]) -> str:
    sections = []
    for chunk in chunks:
        content = str(getattr(chunk, "text", "") or "").strip()
        sections.append(f"--- {_source_name(chunk)} ---\n{content}")
    context = "\n\n".join(sections)
    return (
        "أنت مساعد سياسات الشركة. أجب بالعربية اعتماداً على المقتطفات فقط.\n"
        "إن لم تجد جواباً كافياً في المقتطفات، قل: "
        "لا أجد في سياسات الشركة جواباً واضحاً لهذا السؤال.\n\n"
        f"{context}\n\n"
        f"السؤال: {question}"
    )


def generate_answer(question: str, chunks: Iterable[object]) -> str | None:
    """Generate an answer using the configured provider, or return None."""
    provider = _llm_provider()
    if provider == "retrieval_only":
        return None

    chunk_list = list(chunks)
    if not chunk_list:
        return None
    prompt = _build_prompt(question, chunk_list)

    try:
        if provider == "ollama":
            response = httpx.post(
                f"{os.getenv('OLLAMA_URL', _DEFAULT_OLLAMA_URL).rstrip('/')}/api/chat",
                json={
                    "model": os.getenv("OLLAMA_MODEL", _DEFAULT_OLLAMA_MODEL),
                    "messages": [{"role": "user", "content": prompt}],
                    "stream": False,
                    "options": {"temperature": 0.2, "num_predict": 512},
                },
                timeout=_TIMEOUT_SECONDS,
            )
            response.raise_for_status()
            content = response.json()["message"]["content"]
        elif provider == "nvidia":
            api_key = os.getenv("LLM_API_KEY", "").strip()
            if not api_key:
                return None
            api_base = os.getenv("LLM_API_BASE", _DEFAULT_LLM_API_BASE).rstrip("/")
            response = httpx.post(
                f"{api_base}/chat/completions",
                headers={"Authorization": f"Bearer {api_key}"},
                json={
                    "model": os.getenv("LLM_MODEL", _DEFAULT_LLM_MODEL),
                    "messages": [{"role": "user", "content": prompt}],
                    "temperature": 0.2,
                    "max_tokens": 512,
                },
                timeout=_TIMEOUT_SECONDS,
            )
            response.raise_for_status()
            content = response.json()["choices"][0]["message"]["content"]
        else:
            return None
    except Exception:
        return None

    if not isinstance(content, str):
        return None
    answer = content.strip()
    return answer or None
