from pydantic import BaseModel
from typing import List


class GradeRequest(BaseModel):
    jawaban_kunci: str
    jawaban_mahasiswa: str


class BatchRequest(BaseModel):
    data: List[GradeRequest]