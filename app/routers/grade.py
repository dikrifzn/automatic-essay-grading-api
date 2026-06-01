import logging
from fastapi import APIRouter, HTTPException

logger = logging.getLogger("uvicorn.error")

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
from app.services.grading_service import calculate_weighted_score


def _compact_text(value: str, limit: int = 80) -> str:
    text = " ".join(value.split())
    if len(text) <= limit:
        return text
    return f"{text[:limit].rstrip()}..."


def _log_request(endpoint: str, data: GradeRequest) -> None:
    logger.info(
        "[%s] request | max_score=%s | keywords=%s | kunci(len=%s, preview=%r) | mahasiswa(len=%s, preview=%r)",
        endpoint,
        data.max_score,
        len(data.keywords),
        len(data.jawaban_kunci),
        _compact_text(data.jawaban_kunci),
        len(data.jawaban_mahasiswa),
        _compact_text(data.jawaban_mahasiswa),
    )


def _log_batch_request(batch: BatchRequest) -> None:
    logger.info("[grade/moodle/batch] request | items=%s", len(batch.data))


def _log_response(endpoint: str, *, score: int | float | None = None, results: list[GradeResult] | None = None) -> None:
    if results is not None:
        logger.info(
            "[%s] response | count=%s | scores=%s",
            endpoint,
            len(results),
            [result.score for result in results],
        )
        return

    logger.info("[%s] response | score=%s", endpoint, score)

router = APIRouter(prefix="/grade", tags=["Essay Grading"])
utility_router = APIRouter(tags=["Utility"])


@utility_router.get("/health", response_model=HealthResponse)
def health():
    return HealthResponse(status="ok", model_loaded=model is not None)


@router.post("", response_model=GradeResponse, responses={500: {"model": ErrorResponse}})
def grade(data: GradeRequest):

    try:
        _log_request("grade", data)
        tokens_kunci = preprocess(data.jawaban_kunci)
        tokens_mhs = preprocess(data.jawaban_mahasiswa)
        final_score, similarity, coverage = calculate_weighted_score(
            tokens_kunci,
            tokens_mhs,
            data.max_score,
            data.keywords,
        )
    except Exception:
        raise HTTPException(status_code=500, detail="model prediction failed")

    return GradeResponse(success=True, final_score=final_score, similarity=similarity, coverage=coverage)


@router.post("/moodle", response_model=MoodleGradeResponse, responses={500: {"model": ErrorResponse}})
def moodle_grade(data: GradeRequest):
    try:
        _log_request("grade/moodle", data)
        tokens_kunci = preprocess(data.jawaban_kunci)
        tokens_mhs = preprocess(data.jawaban_mahasiswa)
        final_score, similarity, coverage = calculate_weighted_score(
            tokens_kunci,
            tokens_mhs,
            data.max_score,
            data.keywords,
        )
    except Exception:
        raise HTTPException(status_code=500, detail="model prediction failed")

    response = MoodleGradeResponse(
        success=True,
        final_score=final_score,
        similarity=similarity,
        coverage=coverage,
    )
    _log_response("grade/moodle", score=response.final_score)
    return response


@utility_router.post("/preprocess", response_model=PreprocessResponse)
def test_preprocess(data: TextRequest):

    tokens = preprocess(data.text)

    return PreprocessResponse(success=True, tokens=tokens)


@router.post("/moodle/batch", response_model=BatchResponse)
def batch_grade(batch: BatchRequest):

    results: list[GradeResult] = []

    try:
        _log_batch_request(batch)
        for idx, item in enumerate(batch.data):
            tokens_kunci = preprocess(item.jawaban_kunci)
            tokens_mhs = preprocess(item.jawaban_mahasiswa)

            final_score, _, _ = calculate_weighted_score(
                tokens_kunci,
                tokens_mhs,
                item.max_score,
                item.keywords,
            )

            results.append(
                GradeResult(
                    index=idx,
                    score=final_score,
                )
            )
    except Exception:
        raise HTTPException(status_code=500, detail="model prediction failed")

    response = BatchResponse(results=results)
    _log_response("grade/moodle/batch", results=results)
    return response