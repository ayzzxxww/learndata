from datetime import date, datetime
from typing import Literal
from pydantic import BaseModel, Field
from app.schemas.common import StrictModel


class LearningEventCreate(StrictModel):
    event_key: str = Field(min_length=1, max_length=160, pattern=r"^[a-zA-Z0-9:_-]+$")
    kind: Literal["lesson_start", "lesson_complete", "practice_submit", "python_run"]


class GamificationOut(BaseModel):
    total_xp: int
    current_streak: int
    longest_streak: int
    last_active_date: date | None
    badges: list[str]
    lessons_completed: int
    practices_submitted: int
    python_runs: int
    started_lessons: list[int]


class LearningEventOut(BaseModel):
    event_key: str
    kind: str
    xp_awarded: int
    stats: GamificationOut


class PythonDraftIn(StrictModel):
    code: str = Field(max_length=20000)


class PythonDraftOut(BaseModel):
    lesson_key: str
    code: str
    updated_at: datetime | None
