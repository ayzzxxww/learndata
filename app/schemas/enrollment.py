from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.common import StrictModel

EnrollmentStatus = Literal["active", "completed"]


class EnrollmentCreate(StrictModel):
    student_id: int = Field(ge=1)
    course_id: int = Field(ge=1)

    model_config = ConfigDict(json_schema_extra={"example": {"student_id": 1, "course_id": 1}})


class EnrollmentOut(BaseModel):
    id: int
    student_id: int
    course_id: int
    status: EnrollmentStatus
    enrolled_at: datetime
    completed_at: Optional[datetime] = None
    completed_lecture_ids: list[int]
    final_score: Optional[float] = None
    final_grade: Optional[str] = None


class LectureCompletionOut(BaseModel):
    enrollment_id: int
    lecture_id: int
    lecture_title: str
    completed_at: datetime
    lectures_completed: int
    lectures_total: int
    lectures_percent: float


class NextLecture(BaseModel):
    id: int
    title: str
    order: int


class LectureProgress(BaseModel):
    total: int
    completed: int
    percent: float
    next_lecture: Optional[NextLecture] = None


class PracticeProgress(BaseModel):
    total: int
    graded: int
    pending_grading: int
    earned_points: float
    possible_points: int
    score_percent: float


class ProgressOut(BaseModel):
    enrollment_id: int
    student_id: int
    course_id: int
    status: EnrollmentStatus
    lectures: LectureProgress
    practices: PracticeProgress
    overall_percent: float
    ready_to_complete: bool
    blockers: list[str]


class LeaderboardEntry(BaseModel):
    rank: int
    student_id: int
    student_name: str
    earned_points: float
    score_percent: float
    lectures_completed: int
    status: EnrollmentStatus
