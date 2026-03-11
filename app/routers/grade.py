from fastapi import APIRouter, Depends, Header, HTTPException, status

from app.core.config import settings
from app.models.model_loader import model
from app.schemas.grade_schema import (
    BatchRequest,
    BatchResponse,
    ErrorResponse,
    GradeRequest,
    GradeResponse,
    GradeResult,
    HealthResponse,
    MoodleGradeResponse,
    PreprocessResponse,
    TextRequest,
)
from app.services.preprocessing import preprocess
from app.services.grading_service import calculate_score

router = APIRouter(prefix="/grade", tags=["Essay Grading"])
utility_router = APIRouter(tags=["Utility"])


def _require_api_key(x_api_key: str = Header(..., alias="X-API-Key")) -> None:
    if x_api_key != settings.API_KEY:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="API key tidak valid",
        )


@utility_router.get("/health", response_model=HealthResponse)
def health():
    return HealthResponse(status="ok", model_loaded=model is not None)


@router.post("", response_model=GradeResponse, responses={500: {"model": ErrorResponse}})
def grade(data: GradeRequest, _: None = Depends(_require_api_key)):

    try:
        tokens_kunci = preprocess(data.jawaban_kunci)
        tokens_mhs = preprocess(data.jawaban_mahasiswa)
        score, similarity = calculate_score(tokens_kunci, tokens_mhs, data.max_score)
    except Exception:
        raise HTTPException(status_code=500, detail="model prediction failed")

    return GradeResponse(success=True, score=score, similarity=similarity)


@router.post("/moodle", response_model=MoodleGradeResponse, responses={500: {"model": ErrorResponse}})
def moodle_grade(data: GradeRequest, _: None = Depends(_require_api_key)):
    try:
        tokens_kunci = preprocess(data.jawaban_kunci)
        tokens_mhs = preprocess(data.jawaban_mahasiswa)
        score, _ = calculate_score(tokens_kunci, tokens_mhs, data.max_score)
    except Exception:
        raise HTTPException(status_code=500, detail="model prediction failed")

    return MoodleGradeResponse(success=True, score=score)


@utility_router.post("/preprocess", response_model=PreprocessResponse)
def test_preprocess(data: TextRequest, _: None = Depends(_require_api_key)):

    tokens = preprocess(data.text)

    return PreprocessResponse(success=True, tokens=tokens)


@router.post("/batch", response_model=BatchResponse)
def batch_grade(batch: BatchRequest, _: None = Depends(_require_api_key)):

    results: list[GradeResult] = []

    try:
        for idx, item in enumerate(batch.data):
            tokens_kunci = preprocess(item.jawaban_kunci)
            tokens_mhs = preprocess(item.jawaban_mahasiswa)

            score, _ = calculate_score(tokens_kunci, tokens_mhs, item.max_score)

            results.append(
                GradeResult(
                    index=idx,
                    score=score,
                )
            )
    except Exception:
        raise HTTPException(status_code=500, detail="model prediction failed")

    return BatchResponse(results=results)