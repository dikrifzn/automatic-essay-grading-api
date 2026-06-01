import numpy as np
from sklearn.metrics.pairwise import cosine_similarity

from app.core.config import settings
from app.models.model_loader import model
from app.services.preprocessing import preprocess


def sentence_vector(tokens):

    vectors = []

    for word in tokens:
        if word in model:
            vectors.append(model[word])

    if len(vectors) == 0:
        return np.zeros(model.vector_size)

    return np.mean(vectors, axis=0)


def calculate_similarity(tokens_kunci, tokens_mhs) -> float:
    if not tokens_kunci or not tokens_mhs:
        return 0.0

    v1 = sentence_vector(tokens_kunci)
    v2 = sentence_vector(tokens_mhs)

    similarity = float(cosine_similarity([v1], [v2])[0][0])

    if np.isnan(similarity):
        return 0.0

    return max(0.0, min(1.0, similarity))


def _normalize_keyword_tokens(keywords: list[str] | None) -> list[list[str]]:
    normalized_keywords: list[list[str]] = []

    for keyword in keywords or []:
        keyword_tokens = preprocess(keyword)
        if keyword_tokens:
            normalized_keywords.append(keyword_tokens)

    return normalized_keywords


def keyword_coverage(tokens_mhs, keywords: list[str] | None) -> float:
    normalized_keywords = _normalize_keyword_tokens(keywords)
    if not normalized_keywords:
        return 0.0

    token_set = set(tokens_mhs)
    matched_keywords = 0

    for keyword_tokens in normalized_keywords:
        if all(token in token_set for token in keyword_tokens):
            matched_keywords += 1

    return matched_keywords / len(normalized_keywords)


def calculate_score(tokens_kunci, tokens_mhs, max_score: float = 100.0):
    similarity = calculate_similarity(tokens_kunci, tokens_mhs)
    score = similarity * max_score

    return round(score, settings.SCORE_DECIMALS), round(similarity, settings.SCORE_DECIMALS)


def calculate_weighted_score(tokens_kunci, tokens_mhs, max_score: float = 100.0, keywords: list[str] | None = None):
    similarity = calculate_similarity(tokens_kunci, tokens_mhs)
    coverage = keyword_coverage(tokens_mhs, keywords)
    final_score = (similarity * 0.7 + coverage * 0.3) * max_score

    return (
        round(final_score, settings.SCORE_DECIMALS),
        round(similarity, settings.SCORE_DECIMALS),
        round(coverage, settings.SCORE_DECIMALS),
    )