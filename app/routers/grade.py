from fastapi import APIRouter
from app.schemas.grade_schema import GradeRequest, GradeResponse
from app.services.grading_service import grade_essay

router = APIRouter(
    prefix="/grade",
    tags=["Grading"]
)

@router.post("/", response_model=GradeResponse)
def grade(data: GradeRequest):

    score, similarity = grade_essay(
        data.jawaban_kunci,
        data.jawaban_mahasiswa
    )

    return GradeResponse(
        jawaban_kunci=data.jawaban_kunci,
        jawaban_mahasiswa=data.jawaban_mahasiswa,
        similarity=similarity,
        score=score
    )