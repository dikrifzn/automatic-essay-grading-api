import re

from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk import data
from Sastrawi.Stemmer.StemmerFactory import StemmerFactory


def _load_stopwords() -> set[str]:
    try:
        return set(stopwords.words("indonesian"))
    except LookupError:
        # Fallback when stopwords corpus is not downloaded yet.
        return set()


stop_words = _load_stopwords()

factory = StemmerFactory()
stemmer = factory.create_stemmer()


def _tokenize_text(text: str) -> list[str]:
    try:
        data.find("tokenizers/punkt")
        return word_tokenize(text)
    except LookupError:
        # Keep service available even without punkt resource.
        return re.findall(r"[a-zA-Z]+", text)


def preprocess(text: str) -> list[str]:

    text = text.lower()

    tokens = _tokenize_text(text)

    tokens = [t for t in tokens if t.isalpha() and t not in stop_words]

    tokens = [stemmer.stem(t) for t in tokens]

    return tokens