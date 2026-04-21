import time
from halo import Halo
from pathlib import Path
from gensim.models import KeyedVectors
from app.core.config import settings


model_path = Path(settings.MODEL_PATH)

if not model_path.exists():
    raise FileNotFoundError(
        f"Model FastText tidak ditemukan di '{model_path}'. "
        "Pastikan file model ada dan path sesuai .env"
    )

spinner = Halo(text=f"Memuat model ({model_path})", spinner="dots")
spinner.start()
start = time.time()


model = KeyedVectors.load_word2vec_format(
    str(model_path),
    binary=False,
    limit=settings.MODEL_LIMIT,
)

end = time.time()
spinner.succeed(f"Model berhasil dimuat ({end-start:.2f} detik)")

def get_model_name() -> str:
    return model_path.name