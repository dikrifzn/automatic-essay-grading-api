from fastapi import FastAPI
from app.routers import grade

app = FastAPI(
    title="Automatic Essay Scoring API",
    description="API untuk penilaian esai otomatis menggunakan FastText",
    version="1.0"
)

app.include_router(grade.router)

@app.get("/")
def root():
    return {"message": "Automatic Essay Grading API Running"}