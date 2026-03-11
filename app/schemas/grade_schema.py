from pydantic import BaseModel, Field, field_validator

from app.core.config import settings


class GradeRequest(BaseModel):
    jawaban_kunci: str = Field(..., min_length=1, max_length=settings.MAX_TEXT_LENGTH)
    jawaban_mahasiswa: str = Field(..., min_length=1, max_length=settings.MAX_TEXT_LENGTH)
    max_score: float = Field(..., gt=0)

    @field_validator("jawaban_kunci", "jawaban_mahasiswa")
    @classmethod
    def strip_whitespace(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Tidak boleh kosong")
        return cleaned


class BatchRequest(BaseModel):
    data: list[GradeRequest] = Field(..., min_length=1, max_length=settings.MAX_BATCH_SIZE)


class TextRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=settings.MAX_TEXT_LENGTH)

    @field_validator("text")
    @classmethod
    def strip_text(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Tidak boleh kosong")
        return cleaned


class GradeResult(BaseModel):
    index: int
    score: float


class HealthResponse(BaseModel):
    status: str
    model_loaded: bool


class GradeResponse(BaseModel):
    success: bool
    score: float
    similarity: float


class MoodleGradeResponse(BaseModel):
    success: bool
    score: float


class BatchResponse(BaseModel):
    results: list[GradeResult]


class PreprocessResponse(BaseModel):
    success: bool
    tokens: list[str]


class ErrorResponse(BaseModel):
    success: bool = False
    error: str