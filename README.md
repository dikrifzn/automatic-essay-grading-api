
# 📝 Backend Penilaian Esai Otomatis (FastAPI)

Backend API untuk sistem **penilaian esai otomatis** berbasis Natural Language Processing (NLP).  
Project ini dibuat sebagai bagian dari tugas skripsi.

---

## 🚀 Teknologi yang Digunakan
- Python 3.10+
- FastAPI
- Uvicorn
- SQLAlchemy
- Pydantic
- SQLite / PostgreSQL (opsional)
- Virtual Environment (venv)

---

## 📁 Struktur Project

```
penilaian-esai-otomatis-BE/
├── app/
│    ├── main.py
│    ├── core/
│    ├── db/
│    ├── routers/
│    ├── schemas/
│    └── services/
├── .env
├── .gitignore
├── requirements.txt
└── README.md

````

---

## ⚙️ Instalasi

### 1. Clone Repository
```bash
git clone <url-repository>
cd penilaian-esai-otomatis-BE
````

---

### 2. Buat Virtual Environment

```bash
python -m venv venv
```

Aktifkan virtual environment:

**Windows**

```bash
venv\Scripts\activate
```

**Linux / Mac**

```bash
source venv/bin/activate
```

---

### 3. Install Dependency

```bash
pip install -r requirements.txt
```

---

### 4. Konfigurasi Environment

Buat file `.env` di root project:

```env
DATABASE_URL=sqlite:///./test.db
```

---

## ▶️ Menjalankan Server

```bash
uvicorn app.main:app --reload
```

Server akan berjalan di:

```
http://127.0.0.1:8000
```

---
