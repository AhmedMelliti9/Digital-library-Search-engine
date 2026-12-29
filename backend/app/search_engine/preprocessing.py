"""Text preprocessing for the information retrieval engine.

Pipeline (applied identically to documents and queries):

    normalize -> tokenize -> remove stop words -> light stemming

The implementation is pure standard library (no NLTK) so it stays portable and
fully transparent for the academic evaluation of the search engine.
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field
from functools import lru_cache

from app.config import STOPWORDS_PATH

# Tokens keep internal '+' and '#' so technical terms such as c++, c#, and f#
# survive tokenization. All other punctuation acts as a separator.
_TOKEN_RE = re.compile(r"[a-z0-9]+(?:[+#][a-z0-9]*)*")

# Meaningful single-character tokens (programming languages C and R).
_SINGLE_KEEP = {"c", "r"}

# Multi-character technical terms that must never be stemmed.
_TECH_TERMS = {
    "c++",
    "c#",
    "f#",
    "net",
    "ai",
    "ml",
    "nlp",
    "ir",
    "sql",
    "api",
    "css",
    "html",
    "js",
    "db",
}

_PUNCT_MAP = {
    "\u2018": "'",
    "\u2019": "'",
    "\u201c": '"',
    "\u201d": '"',
    "\u2013": "-",
    "\u2014": "-",
    "\u00a0": " ",
}

_FALLBACK_STOPWORDS = {
    "the",
    "a",
    "an",
    "and",
    "or",
    "of",
    "to",
    "in",
    "is",
    "are",
    "for",
    "on",
    "with",
}

_VOWELS = set("aeiou")


def normalize_text(text: str | None) -> str:
    """Lowercase, transliterate diacritics, and collapse whitespace."""
    if not text:
        return ""
    text = unicodedata.normalize("NFKD", str(text))
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    for source, target in _PUNCT_MAP.items():
        text = text.replace(source, target)
    text = text.lower()
    text = re.sub(r"\s+", " ", text).strip()
    return text


def tokenize(text: str | None) -> list[str]:
    """Split normalized text into tokens, dropping punctuation noise."""
    normalized = normalize_text(text)
    tokens = _TOKEN_RE.findall(normalized)
    return [tok for tok in tokens if len(tok) >= 2 or tok in _SINGLE_KEEP]


def _collapse_doubles(token: str) -> str:
    """Collapse a trailing double consonant: runn -> run, programm -> program."""
    if len(token) >= 2 and token[-1] == token[-2] and token[-1] not in "lsz":
        return token[:-1]
    return token


def light_stem(token: str) -> str:
    """Apply light suffix-stripping rules to reduce inflected forms.

    Only plural, -ing, -ed, and -ly endings are handled, which keeps the
    vocabulary readable while improving recall. Technical terms are preserved.
    """
    if token in _TECH_TERMS or "+" in token or "#" in token:
        return token
    if len(token) <= 3:
        return token

    # Plural forms.
    if token.endswith("ies") and len(token) > 4:
        return token[:-3] + "y"
    if token.endswith("sses"):
        return token[:-2]
    if token.endswith(("xes", "zes", "ches", "shes")):
        return token[:-2]
    if (
        token.endswith("s")
        and not token.endswith(("ss", "us", "is"))
        and len(token) > 3
    ):
        return token[:-1]

    # Verb / adverb forms.
    if token.endswith("ing") and len(token) > 5:
        return _collapse_doubles(token[:-3])
    if token.endswith("ed") and len(token) > 4:
        return _collapse_doubles(token[:-2])
    if token.endswith("ly") and len(token) > 5:
        return token[:-2]

    return token


@lru_cache(maxsize=1)
def get_stopwords() -> frozenset[str]:
    """Load the stop-word list once and cache it."""
    words: set[str] = set()
    try:
        raw = STOPWORDS_PATH.read_text(encoding="utf-8")
    except OSError:
        return frozenset(_FALLBACK_STOPWORDS)

    for line in raw.splitlines():
        word = line.strip().lower()
        if word and not word.startswith("#"):
            words.add(word)
    return frozenset(words) if words else frozenset(_FALLBACK_STOPWORDS)


def remove_stopwords(
    tokens: list[str], stopwords: frozenset[str] | None = None
) -> list[str]:
    stops = get_stopwords() if stopwords is None else stopwords
    return [tok for tok in tokens if tok not in stops]


def preprocess(
    text: str | None,
    *,
    stopwords: frozenset[str] | None = None,
    do_stem: bool = True,
) -> list[str]:
    """Full preprocessing pipeline used for both documents and queries."""
    tokens = tokenize(text)
    tokens = remove_stopwords(tokens, stopwords)
    if do_stem:
        tokens = [light_stem(tok) for tok in tokens]
    return tokens


@dataclass(frozen=True)
class Preprocessor:
    """Reusable preprocessor holding a cached stop-word set."""

    stopwords: frozenset[str] = field(default_factory=get_stopwords)
    do_stem: bool = True

    def preprocess(self, text: str | None) -> list[str]:
        return preprocess(text, stopwords=self.stopwords, do_stem=self.do_stem)

    def __call__(self, text: str | None) -> list[str]:
        return self.preprocess(text)
