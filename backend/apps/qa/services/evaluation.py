import json

from .retrieval import retrieve_chunks


def _normalize(text):
    return " ".join(text.lower().split())


def run_evaluation(questions_path):
    items = json.loads(questions_path.read_text(encoding="utf-8"))
    results = []

    for item in items:
        chunks = retrieve_chunks(item["question"], limit=1)
        got_file = chunks[0].document.filename if chunks else None
        got_text = chunks[0].text if chunks else ""
        detail = ""

        if item.get("expect_no_match"):
            correct = not chunks
            if not correct:
                detail = f"expected no match, got {got_file}"
        else:
            expected_file = item.get("expected_file")
            correct = got_file == expected_file
            if not correct:
                detail = f"expected file {expected_file}, got {got_file}"
            else:
                needles = item.get("expected_contains", [])
                correct = all(
                    _normalize(needle) in _normalize(got_text) for needle in needles
                )
                if not correct:
                    detail = f"excerpt missing {needles}"

        results.append(
            {
                "question": item["question"],
                "expected_file": item.get("expected_file"),
                "got_file": got_file,
                "correct": correct,
                "detail": detail,
            }
        )

    correct_count = sum(result["correct"] for result in results)
    total = len(results)
    return {
        "total": total,
        "correct": correct_count,
        "accuracy": correct_count / total if total else 0.0,
        "results": results,
    }
