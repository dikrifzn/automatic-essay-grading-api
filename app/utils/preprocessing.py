import nltk
from nltk.tokenize import word_tokenize
from nltk.corpus import stopwords
from Sastrawi.Stemmer.StemmerFactory import StemmerFactory

factory = StemmerFactory()
stemmer = factory.create_stemmer()

stop_words = set(stopwords.words("indonesian"))

def preprocess(text):

    text = text.lower()

    tokens = word_tokenize(text)

    tokens = [
        stemmer.stem(t)
        for t in tokens
        if t.isalpha() and t not in stop_words
    ]

    return tokens