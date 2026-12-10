from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.schemas.common import StrictModel

SubmissionStatus = Literal["submitted", "graded"]


class SubmissionCreate(StrictModel):
    practice_id: int = Field(ge=1)
    answer: str = Field(min_length=1, max_length=10000)
    notebook_url: Optional[str] = Field(default=None, max_length=500, pattern=r"^https?://\S+$")

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "practice_id": 1,
                "answer": "df.isna().sum() shows 3 columns with gaps; I used median imputation for price.",
                "notebook_url": "https://example.com/my-notebook",
            }
        }
    )


class GradeSubmission(StrictModel):
    score: float = Field(ge=0, allow_inf_nan=False, description="Points awarded; cannot exceed the practice's max_points.")
    feedback: Optional[str] = Field(default=None, max_length=1000)

    model_config = ConfigDict(
        json_schema_extra={"example": {"score": 8, "feedback": "Good work, justify the imputation choice."}}
    )

    @field_validator("score")
    @classmethod
    def _round_score(cls, value):
        return round(value, 2)


class SubmissionOut(BaseModel):
    id: int
    enrollment_id: int
    student_id: int
    practice_id: int
    practice_title: Optional[str] = None
    attempt: int
    answer: str
    notebook_url: Optional[str] = None
    status: SubmissionStatus
    score: Optional[float] = None
    max_points: Optional[int] = None
    feedback: Optional[str] = None
    submitted_at: datetime
    graded_at: Optional[datetime] = None
