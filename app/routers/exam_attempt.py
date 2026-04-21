from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.database.models import ExamAttempt, User, Exam
from app.schemas.schemas import ExamAttemptCreate, ExamAttemptResponse, ExamAttemptUpdate

router = APIRouter(prefix="/exam-attempts", tags=["Exam Attempts"])


@router.get("", response_model=list[ExamAttemptResponse])
def get_all_exam_attempts(user_id: int = None, exam_id: int = None, db: Session = Depends(get_db)):
    """Get all exam attempts, optionally filtered by user_id or exam_id"""
    query = db.query(ExamAttempt)
    if user_id:
        query = query.filter(ExamAttempt.user_id == user_id)
    if exam_id:
        query = query.filter(ExamAttempt.exam_id == exam_id)
    return query.all()


@router.get("/{attempt_id}", response_model=ExamAttemptResponse)
def get_exam_attempt(attempt_id: int, db: Session = Depends(get_db)):
    """Get a specific exam attempt by ID"""
    attempt = db.query(ExamAttempt).filter(ExamAttempt.id == attempt_id).first()
    if not attempt:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Exam attempt tidak ditemukan"
        )
    return attempt


@router.post("", response_model=ExamAttemptResponse, status_code=status.HTTP_201_CREATED)
def create_exam_attempt(attempt: ExamAttemptCreate, db: Session = Depends(get_db)):
    """Create a new exam attempt (student starts exam)"""
    # Check if user exists
    user = db.query(User).filter(User.id == attempt.user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User tidak ditemukan"
        )

    # Check if exam exists
    exam = db.query(Exam).filter(Exam.id == attempt.exam_id).first()
    if not exam:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Exam tidak ditemukan"
        )

    db_attempt = ExamAttempt(
        user_id=attempt.user_id,
        exam_id=attempt.exam_id
    )
    db.add(db_attempt)
    db.commit()
    db.refresh(db_attempt)
    return db_attempt


@router.put("/{attempt_id}", response_model=ExamAttemptResponse)
def update_exam_attempt(attempt_id: int, attempt: ExamAttemptUpdate, db: Session = Depends(get_db)):
    """Update an exam attempt"""
    db_attempt = db.query(ExamAttempt).filter(ExamAttempt.id == attempt_id).first()
    if not db_attempt:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Exam attempt tidak ditemukan"
        )

    update_data = attempt.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_attempt, field, value)

    db.add(db_attempt)
    db.commit()
    db.refresh(db_attempt)
    return db_attempt


@router.delete("/{attempt_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_exam_attempt(attempt_id: int, db: Session = Depends(get_db)):
    """Delete an exam attempt"""
    db_attempt = db.query(ExamAttempt).filter(ExamAttempt.id == attempt_id).first()
    if not db_attempt:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Exam attempt tidak ditemukan"
        )

    db.delete(db_attempt)
    db.commit()
