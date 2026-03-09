# Backend Penilaian Esai Otomatis (FastAPI)

Backend API untuk penilaian esai otomatis berbahasa Indonesia menggunakan:

- preprocessing NLP (tokenisasi, stopword removal, stemming)
- representasi kata FastText (`cc.id.300.vec`)
- cosine similarity untuk menghasilkan skor 0-100

Project ini digunakan pada konteks skripsi.

## Fitur Utama

- Penilaian satu jawaban (`/grade/`)
- Penilaian batch (`/grade/batch`)
- Uji preprocessing teks (`/grade/preprocess`)
- Health check API (`/grade/health`)

## Stack

- Python
- FastAPI + Uvicorn
- Gensim (FastText word vectors)
- NLTK + Sastrawi (preprocessing bahasa Indonesia)
- Scikit-learn + NumPy (cosine similarity)
- SQLAlchemy + Pydantic Settings (konfigurasi DB tersedia, belum dipakai endpoint grading)

## Struktur Project

```text
penilaian-esai-otomatis-BE/
|- app/
|  |- main.py
|  |- core/
|  |  |- config.py
|  |- db/
|  |  |- database.py
|  |  |- models.py
|  |- models/
|  |  |- model_loader.py
|  |- routers/
|  |  |- grade.py
|  |- schemas/
|  |  |- grade_schema.py
|  |- services/
|  |  |- preprocessing.py
|  |  |- grading_service.py
|  |- utils/
|     |- preprocessing.py
|- model/
|  |- cc.id.300.vec
|- requirements.txt
|- README.md
```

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

Linux/macOS:

```bash
source venv/bin/activate
```

3. Install dependency.

```bash
pip install -r requirements.txt
```

4. Unduh resource NLTK yang dibutuhkan.

```bash
python -m nltk.downloader punkt punkt_tab stopwords
```

5. (Opsional, jika memakai modul DB) buat `.env` di root project.

```env
DATABASE_URL=sqlite:///./test.db
```

6. Download Model FastText (`cc.id.300.vec`) di sini lalu simpan di `model/cc.id.300.vec`

## Menjalankan API

```bash
uvicorn app.main:app --reload
```

Default URL:

- `http://127.0.0.1:8000`
- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`

## Endpoint

1. `GET /`
   Mengembalikan status sederhana bahwa API aktif.

Contoh response:

```json
{
  "message": "Automatic Essay Grading API Running"
}
```

2. `GET /grade/health`
   Health check service grading.

Contoh response:

```json
{
  "status": "running",
  "model": "FastText cc.id.300.vec"
}
```

3. `POST /grade/`
   Hitung skor kemiripan antara jawaban kunci dan jawaban mahasiswa.

Request body:

```json
{
  "jawaban_kunci": "Fotosintesis adalah proses tumbuhan membuat makanan.",
  "jawaban_mahasiswa": "Tumbuhan membuat makanannya sendiri melalui fotosintesis."
}
```

Contoh response:

```json
{
  "jawaban_kunci": "Fotosintesis adalah proses tumbuhan membuat makanan.",
  "jawaban_mahasiswa": "Tumbuhan membuat makanannya sendiri melalui fotosintesis.",
  "score": 92.31
}
```

4. `POST /grade/preprocess`
   Lihat hasil preprocessing teks (token hasil filter + stemming).

Request body:

```json
{
  "text": "Mahasiswa sedang menjelaskan proses fotosintesis pada tumbuhan."
}
```

Contoh response:

```json
{
  "original": "Mahasiswa sedang menjelaskan proses fotosintesis pada tumbuhan.",
  "tokens": ["mahasiswa", "jelas", "proses", "fotosintesis", "tumbuh"]
}
```

5. `POST /grade/batch`
   Penilaian banyak jawaban sekaligus.

Request body:

```json
{
  "data": [
    {
      "jawaban_kunci": "Fotosintesis terjadi di kloroplas.",
      "jawaban_mahasiswa": "Kloroplas adalah tempat fotosintesis berlangsung."
    },
    {
      "jawaban_kunci": "Air mendidih pada suhu 100 derajat Celsius.",
      "jawaban_mahasiswa": "Titik didih air adalah seratus derajat celcius."
    }
  ]
}
```

Contoh response:

```json
{
  "total_data": 2,
  "results": [
    {
      "jawaban_mahasiswa": "Kloroplas adalah tempat fotosintesis berlangsung.",
      "score": 90.14
    },
    {
      "jawaban_mahasiswa": "Titik didih air adalah seratus derajat celcius.",
      "score": 88.77
    }
  ]
}
```

## Catatan Implementasi

- Model FastText dimuat dari `model/cc.id.300.vec` saat aplikasi start.
- Loader membatasi hingga `30000` kata pertama untuk mengurangi beban memori (`app/models/model_loader.py`).
- Skor dihitung dari cosine similarity vektor kalimat rata-rata, lalu dikonversi menjadi skala 0-100 (`app/services/grading_service.py`).
