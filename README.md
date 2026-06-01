# Backend Penilaian Esai Otomatis (FastAPI)

Backend API untuk penilaian esai otomatis berbahasa Indonesia, dioptimalkan untuk integrasi plugin Moodle.

## Fitur Utama

- Endpoint versi API: `/api/v1/...`
- Endpoint khusus plugin Moodle: `POST /api/v1/grade/moodle`
- Validasi input lebih ketat (panjang teks, batch size)
- Keyword coverage untuk mengukur kelengkapan jawaban mahasiswa
- Respons konsisten: `success`, `data`, `meta`
- JWT bearer auth untuk endpoint protected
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

# Gunakan JWT_SECRET_KEY khusus JWT.
# Jika kosong, sistem fallback ke API_KEY (legacy).
JWT_SECRET_KEY=isi_dengan_secret_jwt
JWT_EXPIRE_MINUTES=60
API_KEY=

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
- `POST /api/v1/auth/register`
- `POST /api/v1/auth/login`
- `POST /api/v1/auth/refresh`
- `POST /api/v1/auth/logout`
- `POST /api/v1/grade`
- `POST /api/v1/grade/batch`
- `POST /api/v1/preprocess`
- `POST /api/v1/grade/moodle`

Endpoint yang tidak butuh auth:

- `GET /`
- `GET /api/v1/health`
- `POST /api/v1/auth/register`
- `POST /api/v1/auth/login`
- `POST /api/v1/auth/refresh`
- `POST /api/v1/grade/moodle`

Untuk endpoint protected lainnya, kirim header berikut:

```http
Authorization: Bearer <access_token>
```

Contoh login untuk mendapatkan JWT:

```http
POST /api/v1/auth/login
Content-Type: application/json
```

```json
{
  "email": "user@kampus.ac.id",
  "password": "rahasia"
}
```

Contoh response:

```json
{
  "success": true,
  "access_token": "<jwt_access_token>",
  "refresh_token": "<jwt_refresh_token>",
  "token_type": "bearer",
  "role": "mahasiswa"
}
```

Contoh register user baru:

```http
POST /api/v1/auth/register
Content-Type: application/json
```

```json
{
  "name": "Budi Santoso",
  "role": "mahasiswa",
  "identity_number": "220123456",
  "email": "budi@kampus.ac.id",
  "password": "rahasia"
}
```

Contoh response register:

```json
{
  "success": true,
  "message": "Registrasi berhasil",
  "access_token": "<jwt_access_token>",
  "refresh_token": "<jwt_refresh_token>",
  "token_type": "bearer",
  "role": "mahasiswa"
}
```

Contoh refresh token:

```http
POST /api/v1/auth/refresh
Content-Type: application/json
```

```json
{
  "refresh_token": "<jwt_refresh_token>"
}
```

Contoh response refresh:

```json
{
  "success": true,
  "access_token": "<jwt_access_token_baru>",
  "refresh_token": "<jwt_refresh_token_baru>",
  "token_type": "bearer",
  "role": "mahasiswa"
}
```

Contoh logout:

```http
POST /api/v1/auth/logout
Authorization: Bearer <access_token>
Content-Type: application/json
```

```json
{
  "refresh_token": "<jwt_refresh_token>"
}
```

Jika `refresh_token` dikirim, access token dan refresh token akan sama-sama masuk blacklist database agar sesi benar-benar dicabut walaupun server restart.

Data login dibaca dari tabel `users` pada database, dengan kolom:

- `name`
- `role` (`mahasiswa` atau `dosen`)
- `identity_number` (NIM untuk mahasiswa / NIDN untuk dosen)
- `email`
- `password` (disimpan dalam format hash PBKDF2)

## Contoh Integrasi Moodle

Request ke endpoint Moodle:

```http
POST /api/v1/grade/moodle
Content-Type: application/json
```

```json
{
  "jawaban_kunci": "Fotosintesis adalah proses tumbuhan membuat makanan.",
  "jawaban_mahasiswa": "Tumbuhan membuat makanannya sendiri melalui fotosintesis.",
  "keywords": ["fotosintesis", "makanan", "cahaya matahari"],
  "max_score": 10
}
```

Contoh response:

```json
{
  "success": true,
  "final_score": 8.1,
  "similarity": 0.84,
  "coverage": 0.67
}
```

Contoh response endpoint `POST /api/v1/grade`:

```json
{
  "success": true,
  "final_score": 8.1,
  "similarity": 0.84,
  "coverage": 0.67
}
```

Contoh request body FastAPI untuk endpoint grading:

```json
{
  "jawaban_kunci": "Fotosintesis adalah proses tumbuhan membuat makanan menggunakan cahaya matahari.",
  "jawaban_mahasiswa": "Tumbuhan membuat makanan sendiri melalui fotosintesis dengan bantuan cahaya.",
  "keywords": ["fotosintesis", "cahaya matahari", "klorofil"],
  "max_score": 10
}
```

Contoh response JSON:

```json
{
  "success": true,
  "final_score": 8.1,
  "similarity": 0.84,
  "coverage": 0.67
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
