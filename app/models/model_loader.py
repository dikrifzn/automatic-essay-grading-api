from gensim.models import KeyedVectors

print("Loading FastText...")

model = KeyedVectors.load_word2vec_format(
    "model/cc.id.300.vec",
    binary=False,
    limit=30000
)

print("FastText Loaded")