from nltk.tokenize import word_tokenize
from nltk.corpus import stopwords
from Sastrawi.Stemmer.StemmerFactory import StemmerFactory

stop_words = set(stopwords.words('indonesian'))

factory = StemmerFactory()
stemmer = factory.create_stemmer()


def preprocess(text):

    text = text.lower()

    tokens = word_tokenize(text)

    tokens = [t for t in tokens if t.isalpha() and t not in stop_words]

    tokens = [stemmer.stem(t) for t in tokens]

    return tokens