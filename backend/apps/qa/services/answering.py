from .llm import generate_answer
from .retrieval import NO_MATCH_MESSAGE, retrieve_chunks


class NoMatchError(Exception):
    def __init__(self):
        super().__init__(NO_MATCH_MESSAGE)


def answer_question(question):
    chunks = retrieve_chunks(question)
    if not chunks:
        raise NoMatchError

    primary = chunks[0]
    source_file = primary.document.filename
    generated = generate_answer(question, chunks)
    if generated is None:
        text = primary.text.strip()
        if len(text) > 600:
            text = text[:599].rstrip() + "…"
    else:
        text = generated

    return {
        "answer": f"{text}\n\nالمصدر: {source_file}",
        "source_file": source_file,
        "score": float(primary.score),
    }
