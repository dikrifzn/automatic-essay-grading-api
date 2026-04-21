from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.database.models import Exam
from app.schemas.schemas import ExamCreate, ExamResponse, ExamUpdate

router = APIRouter(prefix="/exams", tags=["Exams"])


@router.get("", response_model=list[ExamResponse])
def get_all_exams(db: Session = Depends(get_db)):
    """Get all exams"""
    exams = db.query(Exam).all()
    return exams


@router.get("/{exam_id}", response_model=ExamResponse)
def get_exam(exam_id: int, db: Session = Depends(get_db)):
    """Get a specific exam by ID"""
    exam = db.query(Exam).filter(Exam.id == exam_id).first()
    if not exam:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Exam tidak ditemukan"
        )
    return exam


@router.post("", response_model=ExamResponse, status_code=status.HTTP_201_CREATED)
def create_exam(exam: ExamCreate, db: Session = Depends(get_db)):
    """Create a new exam"""
    db_exam = Exam(
        title=exam.title,
        duration=exam.duration,
        start=exam.start,
        deadline=exam.deadline,
        status=exam.status
    )
    db.add(db_exam)
    db.commit()
    db.refresh(db_exam)
    return db_exam


@router.put("/{exam_id}", response_model=ExamResponse)
def update_exam(exam_id: int, exam: ExamUpdate, db: Session = Depends(get_db)):
    """Update an exam"""
    db_exam = db.query(Exam).filter(Exam.id == exam_id).first()
    if not db_exam:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Exam tidak ditemukan"
        )

    update_data = exam.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_exam, field, value)

    db.add(db_exam)
    db.commit()
    db.refresh(db_exam)
    return db_exam


@router.delete("/{exam_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_exam(exam_id: int, db: Session = Depends(get_db)):
    """Delete an exam"""
    db_exam = db.query(Exam).filter(Exam.id == exam_id).first()
    if not db_exam:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Exam tidak ditemukan"
        )

    db.delete(db_exam)
    db.commit()
