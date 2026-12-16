from apps.qa.services.arabic_text import (
    count_distinct_matched_tokens,
    has_phrase_overlap,
    normalize_arabic,
    strong_lexical_match,
    tokenize_arabic,
)
from apps.qa.services.chunker import chunk_text
from apps.qa.services.lexical_gate import passes_lexical_gate


def test_normalizes_arabic_diacritics_tatweel_and_letter_forms():
    assert normalize_arabic("إِجَازَةٌ سَنَوِيَّة الأحدى") == "اجازه سنويه الاحدي"


def test_stems_prefixes_and_drops_stopwords():
    assert "اجازه" in tokenize_arabic("ما هي الإجازة؟")
    assert "ما" not in tokenize_arabic("ما هي الإجازة؟")


def test_gate_accepts_two_distinct_stemmed_tokens():
    question = "كم يوم إجازة سنوية للموظف؟"
    chunk = "يحصل الموظف على ثلاثين يوماً إجازة سنوية."
    assert count_distinct_matched_tokens(question, chunk) >= 2
    assert passes_lexical_gate(question, chunk)


def test_gate_accepts_phrase_overlap():
    assert has_phrase_overlap("حد ترحيل الإجازة", "يكون ترحيل الإجازة محدوداً")


def test_gate_rejects_one_or_no_matching_tokens():
    assert not strong_lexical_match("كم يوم إجازة سنوية؟", "ينص الدليل على السلوك المهني")
    assert not passes_lexical_gate("ما عاصمة فرنسا؟", "ساعات الدوام الرسمية")


def test_chunker_uses_seventy_words_and_twelve_word_overlap():
    chunks = chunk_text(" ".join(f"w{index}" for index in range(150)))
    assert len(chunks[0].split()) == 70
    assert chunks[0].split()[-12:] == chunks[1].split()[:12]
    assert len(chunks) == 3
