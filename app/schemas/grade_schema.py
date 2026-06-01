from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.core.config import settings


class GradeRequest(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "jawaban_kunci": "Fotosintesis adalah proses tumbuhan membuat makanan menggunakan cahaya matahari.",
                "jawaban_mahasiswa": "Tumbuhan membuat makanan sendiri melalui fotosintesis dengan bantuan cahaya.",
                "keywords": ["fotosintesis", "cahaya matahari", "klorofil"],
                "max_score": 10,
            }
        }
    )

    jawaban_kunci: str = Field(..., min_length=1, max_length=settings.MAX_TEXT_LENGTH)
    jawaban_mahasiswa: str = Field(..., min_length=1, max_length=settings.MAX_TEXT_LENGTH)
    keywords: list[str] = Field(default_factory=list)
    max_score: float = Field(..., gt=0)

    @field_validator("jawaban_kunci", "jawaban_mahasiswa")
    @classmethod
    def strip_whitespace(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Tidak boleh kosong")
        return cleaned

    @field_validator("keywords", mode="before")
    @classmethod
    def normalize_keywords(cls, value):
        if value is None:
            return []

        if isinstance(value, str):
            cleaned_keyword = value.strip()
            return [cleaned_keyword] if cleaned_keyword else []

        cleaned_keywords: list[str] = []
        for keyword in value:
            if keyword is None:
                continue

            cleaned_keyword = str(keyword).strip()
            if cleaned_keyword:
                cleaned_keywords.append(cleaned_keyword)

        return cleaned_keywords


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
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "success": True,
                "final_score": 8.1,
                "similarity": 0.84,
                "coverage": 0.6,
            }
        }
    )

    success: bool
    final_score: float
    similarity: float
    coverage: float


class MoodleGradeResponse(GradeResponse):
    pass


class BatchResponse(BaseModel):
    results: list[GradeResult]


class PreprocessResponse(BaseModel):
    success: bool
    tokens: list[str]


class ErrorResponse(BaseModel):
    success: bool = False
    error: str