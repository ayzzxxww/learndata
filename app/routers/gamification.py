from fastapi import APIRouter, Depends, Path
from app.dependencies import get_current_user
from app.schemas.gamification import (
    GamificationOut, LearningEventCreate, LearningEventOut, PythonDraftIn, PythonDraftOut,
)
from app.services import gamification_service

router = APIRouter(prefix="/learning", tags=["Learning experience"])


@router.get("/stats", response_model=GamificationOut, summary="Get the learner's synced XP, streak and badges")
def get_learning_stats(user=Depends(get_current_user)):
    return gamification_service.get_stats(user["student_id"])


@router.post("/events", response_model=LearningEventOut, summary="Record an idempotent learning action")
def record_learning_event(payload: LearningEventCreate, user=Depends(get_current_user)):
    return gamification_service.award_event(user["student_id"], payload.event_key, payload.kind)


@router.get("/drafts/{lesson_key}", response_model=PythonDraftOut, summary="Load a saved Python draft")
def get_python_draft(lesson_key: str = Path(min_length=1, max_length=100, pattern=r"^[a-zA-Z0-9:_-]+$"), user=Depends(get_current_user)):
    return gamification_service.get_draft(user["student_id"], lesson_key)


@router.put("/drafts/{lesson_key}", response_model=PythonDraftOut, summary="Save a Python draft")
def save_python_draft(payload: PythonDraftIn, lesson_key: str = Path(min_length=1, max_length=100, pattern=r"^[a-zA-Z0-9:_-]+$"), user=Depends(get_current_user)):
    return gamification_service.save_draft(user["student_id"], lesson_key, payload.code)
