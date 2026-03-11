# Backend Penilaian Esai Otomatis (FastAPI)

Backend API untuk penilaian esai otomatis berbahasa Indonesia, dioptimalkan untuk integrasi plugin Moodle.

## Fitur Utama

- Endpoint versi API: `/api/v1/...`
- Endpoint khusus plugin Moodle: `POST /api/v1/grade/moodle`
- Validasi input lebih ketat (panjang teks, batch size)
- Respons konsisten: `success`, `data`, `meta`
- API key wajib via header `X-API-Key`
- CORS bisa dikonfigurasi via `.env`

## Stack

- Python
- FastAPI + Uvicorn
- Gensim (FastText word vectors)
- NLTK + Sastrawi (preprocessing bahasa Indonesia)
- Scikit-learn + NumPy (cosine similarity)

## Setup

1. Buat virtual environment.

```bash
python -m venv venv
```

2. Aktifkan virtual environment.

Windows:

```bash
venv\Scripts\activate
```

3. Install dependency.

```bash
pip install -r requirements.txt
```

4. Unduh resource NLTK.

```bash
python -m nltk.downloader punkt punkt_tab stopwords
```

5. Buat `.env` (contoh):

```env
APP_NAME=Automatic Essay Scoring API
APP_VERSION=1.1.0
API_PREFIX=/api/v1

DATABASE_URL=sqlite:///./test.db

MODEL_PATH=model/cc.id.300.vec
MODEL_LIMIT=30000

API_KEY=isi_dengan_token_rahasia

# Gunakan * untuk development, atau isi origin dipisah koma
ALLOWED_ORIGINS=http://localhost,http://127.0.0.1:3000

MAX_TEXT_LENGTH=2000
MAX_BATCH_SIZE=100
SCORE_DECIMALS=2
```

6. Pastikan model FastText tersedia di `model/cc.id.300.vec`. dapat di download di :
- [fasttext.cc](https://fasttext.cc/docs/en/crawl-vectors.html)
- [gdrive](https://drive.google.com/file/d/1cEL_IMzSW262Z0ftNMfGnYGkXZN_xvCz/view?usp=sharing)

## Menjalankan API

```bash
uvicorn app.main:app --reload
```

Dokumentasi:

- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`

## Endpoint

- `GET /`
- `GET /api/v1/health`
- `POST /api/v1/grade`
- `POST /api/v1/grade/batch`
- `POST /api/v1/preprocess`
- `POST /api/v1/grade/moodle`

Kirim header berikut pada setiap request protected endpoint:

```http
X-API-Key: isi_dengan_token_rahasia
```

## Contoh Integrasi Moodle

Request ke endpoint Moodle:

```http
POST /api/v1/grade/moodle
Content-Type: application/json
X-API-Key: isi_dengan_token_rahasia
```

```json
{
  "jawaban_kunci": "Fotosintesis adalah proses tumbuhan membuat makanan.",
  "jawaban_mahasiswa": "Tumbuhan membuat makanannya sendiri melalui fotosintesis.",
  "max_score": 10
}
```

Contoh response:

```json
{
  "success": true,
  "score": 8.4
}
```

Contoh response endpoint `POST /api/v1/grade`:

```json
{
  "success": true,
  "score": 8.4,
  "similarity": 0.84
}
```

Contoh response endpoint `POST /api/v1/grade/batch`:

```json
{
  "results": [
    {
      "index": 0,
      "score": 8
    },
    {
      "index": 1,
      "score": 7.5
    }
  ]
}
```
