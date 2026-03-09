from pydantic import BaseModel


class GradeRequest(BaseModel):
    jawaban_kunci: str
    jawaban_mahasiswa: str


class GradeResponse(BaseModel):
    jawaban_kunci: str
    jawaban_mahasiswa: str
    similarity: float
    score: float