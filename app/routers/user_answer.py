from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.database.models import UserAnswer, ExamAttempt, Question
from app.schemas.schemas import UserAnswerCreate, UserAnswerResponse, UserAnswerUpdate
from app.services.grading_service import calculate_score
from app.services.preprocessing import preprocess

router = APIRouter(prefix="/user-answers", tags=["User Answers"])


@router.get("", response_model=list[UserAnswerResponse])
def get_all_user_answers(attempt_id: int = None, question_id: int = None, db: Session = Depends(get_db)):
    """Get all user answers, optionally filtered by attempt_id or question_id"""
    query = db.query(UserAnswer)
    if attempt_id:
        query = query.filter(UserAnswer.attempt_id == attempt_id)
    if question_id:
        query = query.filter(UserAnswer.question_id == question_id)
    return query.all()


@router.get("/{answer_id}", response_model=UserAnswerResponse)
def get_user_answer(answer_id: int, db: Session = Depends(get_db)):
    """Get a specific user answer by ID"""
    answer = db.query(UserAnswer).filter(UserAnswer.id == answer_id).first()
    if not answer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User answer tidak ditemukan"
        )
    return answer


@router.post("", response_model=UserAnswerResponse, status_code=status.HTTP_201_CREATED)
def create_user_answer(answer: UserAnswerCreate, db: Session = Depends(get_db)):
    """Create a new user answer"""
    # Check if attempt exists
    attempt = db.query(ExamAttempt).filter(ExamAttempt.id == answer.attempt_id).first()
    if not attempt:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Exam attempt tidak ditemukan"
        )

    # Check if question exists
    question = db.query(Question).filter(Question.id == answer.question_id).first()
    if not question:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Pertanyaan tidak ditemukan"
        )

    db_answer = UserAnswer(
        attempt_id=answer.attempt_id,
        question_id=answer.question_id,
        answer_text=answer.answer_text
    )
    db.add(db_answer)
    db.commit()
    db.refresh(db_answer)
    return db_answer


@router.put("/{answer_id}", response_model=UserAnswerResponse)
def update_user_answer(answer_id: int, answer: UserAnswerUpdate, db: Session = Depends(get_db)):
    """Update a user answer"""
    db_answer = db.query(UserAnswer).filter(UserAnswer.id == answer_id).first()
    if not db_answer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User answer tidak ditemukan"
        )

    update_data = answer.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_answer, field, value)

    db.add(db_answer)
    db.commit()
    db.refresh(db_answer)
    return db_answer


@router.delete("/{answer_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user_answer(answer_id: int, db: Session = Depends(get_db)):
    """Delete a user answer"""
    db_answer = db.query(UserAnswer).filter(UserAnswer.id == answer_id).first()
    if not db_answer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User answer tidak ditemukan"
        )

    db.delete(db_answer)
    db.commit()


@router.post("/{answer_id}/grade", response_model=UserAnswerResponse)
def grade_user_answer(answer_id: int, max_score: int = 100, db: Session = Depends(get_db)):
    """Grade a user answer automatically"""
    db_answer = db.query(UserAnswer).filter(UserAnswer.id == answer_id).first()
    if not db_answer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User answer tidak ditemukan"
        )

    question = db.query(Question).filter(Question.id == db_answer.question_id).first()
    if not question or not question.sample_answer:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Pertanyaan tidak memiliki sample answer untuk penilaian"
        )

    try:
        tokens_kunci = preprocess(question.sample_answer)
        tokens_mhs = preprocess(db_answer.answer_text)
        score, similarity = calculate_score(tokens_kunci, tokens_mhs, max_score)
        
        db_answer.score = score
        db_answer.feedback = f"Similarity: {similarity:.2%}"
        
        db.add(db_answer)
        db.commit()
        db.refresh(db_answer)
        return db_answer
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Grading failed: {str(e)}"
        )
