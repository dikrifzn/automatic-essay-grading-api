from fastapi import APIRouter
from app.schemas.grade_schema import GradeRequest, BatchRequest
from app.services.preprocessing import preprocess
from app.services.grading_service import calculate_score
from pydantic import BaseModel

router = APIRouter(
    prefix="/grade",
    tags=["Essay Grading"]
)


@router.get("/health")
def health():
    return {
        "status": "running",
        "model": "FastText cc.id.300.vec"
    }


@router.post("/")
def grade(data: GradeRequest):

    tokens_kunci = preprocess(data.jawaban_kunci)
    tokens_mhs = preprocess(data.jawaban_mahasiswa)

    score = calculate_score(tokens_kunci, tokens_mhs)

    return {
        "jawaban_kunci": data.jawaban_kunci,
        "jawaban_mahasiswa": data.jawaban_mahasiswa,
        "score": score
    }

class TextRequest(BaseModel):
    text: str

@router.post("/preprocess")
def test_preprocess(data: TextRequest):

    tokens = preprocess(data.text)

    return {
        "original": data.text,
        "tokens": tokens
    }


@router.post("/batch")
def batch_grade(batch: BatchRequest):

    results = []

    for item in batch.data:

        tokens_kunci = preprocess(item.jawaban_kunci)
        tokens_mhs = preprocess(item.jawaban_mahasiswa)

        score = calculate_score(tokens_kunci, tokens_mhs)

        results.append({
            "jawaban_mahasiswa": item.jawaban_mahasiswa,
            "score": score
        })

    return {
        "total_data": len(results),
        "results": results
    }