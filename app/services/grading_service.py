import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from app.models.model_loader import model


def sentence_vector(tokens):

    vectors = []

    for word in tokens:
        if word in model:
            vectors.append(model[word])

    if len(vectors) == 0:
        return np.zeros(model.vector_size)

    return np.mean(vectors, axis=0)


def calculate_score(tokens_kunci, tokens_mhs):

    v1 = sentence_vector(tokens_kunci)
    v2 = sentence_vector(tokens_mhs)

    similarity = float(cosine_similarity([v1], [v2])[0][0])

    score = similarity * 100

    return round(score,2)