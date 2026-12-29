from __future__ import annotations

import pytest

from app.search_engine.preprocessing import (
    Preprocessor,
    get_stopwords,
    light_stem,
    normalize_text,
    preprocess,
    remove_stopwords,
    tokenize,
)


def test_normalize_text_lowercases_and_collapses_whitespace():
    assert normalize_text("  The   QUICK\tBrown  Fox  ") == "the quick brown fox"


def test_normalize_text_strips_diacritics_and_normalizes_dashes():
    assert normalize_text("Café naïve") == "cafe naive"
    assert normalize_text("alpha—beta") == "alpha-beta"


def test_tokenize_removes_punctuation_but_keeps_technical_terms():
    tokens = tokenize("Hello, world! C++ and C# and F#.")
    assert tokens == ["hello", "world", "c++", "and", "c#", "and", "f#"]


def test_tokenize_keeps_c_and_r_single_letters():
    assert tokenize("C and R") == ["c", "and", "r"]


def test_tokenize_handles_hyphens_and_dots():
    assert tokenize("machine-learning, AI/ML. Node.js") == [
        "machine",
        "learning",
        "ai",
        "ml",
        "node",
        "js",
    ]


def test_tokenize_empty_input():
    assert tokenize("") == []
    assert tokenize(None) == []
    assert tokenize("   ,.;!   ") == []


def test_remove_stopwords():
    tokens = ["the", "running", "of", "the", "bulls"]
    assert remove_stopwords(tokens) == ["running", "bulls"]


def test_stopwords_are_loaded_from_file():
    stops = get_stopwords()
    assert "the" in stops
    assert "and" in stops
    assert len(stops) > 100


@pytest.mark.parametrize(
    "word,expected",
    [
        ("running", "run"),
        ("stopped", "stop"),
        ("studies", "study"),
        ("libraries", "library"),
        ("programming", "program"),
        ("programs", "program"),
        ("classes", "class"),
        ("databases", "database"),
        ("quickly", "quick"),
        ("analysis", "analysis"),
        ("business", "business"),
        ("c++", "c++"),
        ("c#", "c#"),
    ],
)
def test_light_stem(word, expected):
    assert light_stem(word) == expected


def test_light_stem_never_empty():
    for word in ("as", "is", "ing", "ed", "s"):
        assert light_stem(word)


def test_full_pipeline_filters_and_stems():
    tokens = preprocess("The Running Programs are Studying Databases quickly")
    assert "the" not in tokens
    assert "are" not in tokens
    assert tokens == ["run", "program", "study", "database", "quick"]


def test_query_and_document_preprocess_consistently():
    assert preprocess("Machine Learning") == preprocess("machine learning")
    assert preprocess("Machine Learning") == ["machine", "learn"]


def test_technical_terms_survive_full_pipeline():
    tokens = preprocess("C++ C# F# .NET AI ML SQL")
    assert tokens == ["c++", "c#", "f#", "net", "ai", "ml", "sql"]


def test_years_are_preserved():
    assert preprocess("1984") == ["1984"]


def test_empty_and_none_return_empty_list():
    assert preprocess("") == []
    assert preprocess(None) == []


def test_preprocessor_class_is_reusable():
    preprocessor = Preprocessor()
    assert preprocessor("The Neural Networks") == ["neural", "network"]
    assert preprocessor("The Neural Networks") == preprocessor("the neural networks")
