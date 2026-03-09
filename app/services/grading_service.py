import numpy as np
from nltk.tokenize import word_tokenize
from nltk.corpus import stopwords
from sklearn.metrics.pairwise import cosine_similarity
from Sastrawi.Stemmer.StemmerFactory import StemmerFactory

from app.models.fasttext_loader import model

stop_words = set(stopwords.words("indonesian"))

factory = StemmerFactory()
stemmer = factory.create_stemmer()


def preprocess(text):

    text = text.lower()
    tokens = word_tokenize(text)

    tokens = [t for t in tokens if t.isalpha()]
    tokens = [t for t in tokens if t not in stop_words]

    tokens = [stemmer.stem(t) for t in tokens]

    return tokens


def sentence_vector(tokens):

    vectors = []

    for word in tokens:
        if word in model:
            vectors.append(model[word])

    if len(vectors) == 0:
        return np.zeros(model.vector_size)

    return np.mean(vectors, axis=0)


def grade_essay(jawaban_kunci, jawaban_mahasiswa):

    tokens_kunci = preprocess(jawaban_kunci)
    tokens_mhs = preprocess(jawaban_mahasiswa)

    vector_kunci = sentence_vector(tokens_kunci)
    vector_mhs = sentence_vector(tokens_mhs)

    similarity = cosine_similarity([vector_kunci], [vector_mhs])[0][0]

    score = similarity * 100

    return round(score, 2), round(similarity, 3)