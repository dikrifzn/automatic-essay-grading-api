import numpy as np
from sklearn.metrics.pairwise import cosine_similarity

from app.core.config import settings
from app.models.model_loader import model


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


def calculate_score(tokens_kunci, tokens_mhs, max_score: float = 100.0):
    similarity = calculate_similarity(tokens_kunci, tokens_mhs)
    score = similarity * max_score

    return round(score, settings.SCORE_DECIMALS), round(similarity, settings.SCORE_DECIMALS)