from app.core.config import settings


def ngrams(text: str, n: int) -> set[str]:
    tokens = [t for t in text.lower().split() if t.strip()]
    if len(tokens) < n:
        return set()
    return {" ".join(tokens[i : i + n]) for i in range(len(tokens) - n + 1)}


def jaccard(a: set[str], b: set[str]) -> float:
    if not a or not b:
        return 0.0
    inter = a.intersection(b)
    union = a.union(b)
    return len(inter) / max(len(union), 1)


def max_similarity(text: str, corpus: list[str]) -> float:
    if not corpus:
        return 0.0
    a = ngrams(text, settings.SIMILARITY_NGRAM)
    if not a:
        return 0.0
    return max(jaccard(a, ngrams(c, settings.SIMILARITY_NGRAM)) for c in corpus)
