from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field


# ======================
# USER SCHEMAS
# ======================
class UserBase(BaseModel):
    email: str = Field(..., min_length=1)
    name: str = Field(..., min_length=1)
    identity_number: str = Field(..., min_length=1)
    role: str = Field(..., pattern="^(mahasiswa|dosen)$")


class UserCreate(UserBase):
    password: str = Field(..., min_length=1)


class UserUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    password: Optional[str] = None


class UserResponse(UserBase):
    id: int

    class Config:
        from_attributes = True


# ======================
# EXAM SCHEMAS
# ======================
class ExamBase(BaseModel):
    title: str = Field(..., min_length=1)
    duration: int = Field(..., gt=0)  # dalam menit
    start: datetime
    deadline: datetime
    status: str = Field(..., pattern="^(draft|active|closed)$")


class ExamCreate(ExamBase):
    pass


class ExamUpdate(BaseModel):
    title: Optional[str] = None
    duration: Optional[int] = None
    start: Optional[datetime] = None
    deadline: Optional[datetime] = None
    status: Optional[str] = None


class ExamResponse(ExamBase):
    id: int
    questions: Optional[List["QuestionResponse"]] = []

    class Config:
        from_attributes = True


# ======================
# QUESTION SCHEMAS
# ======================
class QuestionBase(BaseModel):
    question_text: str = Field(..., min_length=1)
    sample_answer: Optional[str] = None
    exam_id: int


class QuestionCreate(QuestionBase):
    pass


class QuestionUpdate(BaseModel):
    question_text: Optional[str] = None
    sample_answer: Optional[str] = None


class QuestionResponse(QuestionBase):
    id: int

    class Config:
        from_attributes = True


# ======================
# EXAM ATTEMPT SCHEMAS
# ======================
class ExamAttemptBase(BaseModel):
    user_id: int
    exam_id: int


class ExamAttemptCreate(ExamAttemptBase):
    pass


class ExamAttemptUpdate(BaseModel):
    end_time: Optional[datetime] = None
    total_score: Optional[int] = None


class ExamAttemptResponse(BaseModel):
    id: int
    user_id: int
    exam_id: int
    start_time: datetime
    end_time: Optional[datetime] = None
    total_score: Optional[int] = None
    answers: Optional[List["UserAnswerResponse"]] = []

    class Config:
        from_attributes = True


# ======================
# USER ANSWER SCHEMAS
# ======================
class UserAnswerBase(BaseModel):
    attempt_id: int
    question_id: int
    answer_text: str = Field(..., min_length=1)


class UserAnswerCreate(UserAnswerBase):
    pass


class UserAnswerUpdate(BaseModel):
    answer_text: Optional[str] = None
    score: Optional[int] = None
    feedback: Optional[str] = None


class UserAnswerResponse(BaseModel):
    id: int
    attempt_id: int
    question_id: int
    answer_text: str
    score: Optional[int] = None
    feedback: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


# ======================
# ERROR SCHEMAS
# ======================
class ErrorResponse(BaseModel):
    detail: str
    status_code: int


# Update forward references
ExamResponse.model_rebuild()
ExamAttemptResponse.model_rebuild()
