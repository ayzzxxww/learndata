from datetime import datetime
from typing import ClassVar, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.schemas.common import StrictModel, UpdateModel

Difficulty = Literal["easy", "medium", "hard"]
PracticeStatus = Literal["draft", "published", "archived"]


def _clean_tasks(tasks: Optional[list]) -> Optional[list]:
    if tasks is None:
        return None
    cleaned = [task.strip() for task in tasks]
    if any(not task or len(task) > 500 for task in cleaned):
        raise ValueError("each task must be 1-500 characters")
    return cleaned


class PracticeCreate(StrictModel):
    title: str = Field(min_length=3, max_length=120)
    description: str = Field(default="", max_length=2000)
    difficulty: Difficulty = "easy"
    max_points: int = Field(default=10, ge=1, le=100)
    tasks: list[str] = Field(min_length=1, max_length=20)
    dataset: Optional[str] = Field(default=None, max_length=200)
    lecture_id: Optional[int] = Field(
        default=None, ge=1,
        description="Optional prerequisite lecture from the same course.",
    )
    max_attempts: int = Field(default=3, ge=1, le=10)

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "title": "Fix Missing Values",
                "description": "Clean a customer table with gaps.",
                "difficulty": "medium",
                "max_points": 20,
                "tasks": [
                    "Choose a strategy for each column with missing values",
                    "Apply the strategies with pandas",
                    "Show before/after missing value counts",
                ],
                "dataset": "customers_missing.csv",
                "lecture_id": None,
                "max_attempts": 3,
            }
        }
    )

    @field_validator("tasks")
    @classmethod
    def _tasks(cls, value):
        return _clean_tasks(value)


class PracticeUpdate(UpdateModel):
    nullable_fields: ClassVar[frozenset] = frozenset({"lecture_id", "dataset"})

    title: Optional[str] = Field(default=None, min_length=3, max_length=120)
    description: Optional[str] = Field(default=None, max_length=2000)
    difficulty: Optional[Difficulty] = None
    max_points: Optional[int] = Field(default=None, ge=1, le=100)
    tasks: Optional[list[str]] = Field(default=None, min_length=1, max_length=20)
    dataset: Optional[str] = Field(default=None, max_length=200)
    lecture_id: Optional[int] = Field(default=None, ge=1)
    max_attempts: Optional[int] = Field(default=None, ge=1, le=10)

    model_config = ConfigDict(json_schema_extra={"example": {"difficulty": "hard"}})

    @field_validator("tasks")
    @classmethod
    def _tasks(cls, value):
        return _clean_tasks(value)


class PracticeOut(BaseModel):
    id: int
    course_id: int
    title: str
    description: str
    difficulty: Difficulty
    max_points: int
    tasks: list[str]
    dataset: Optional[str]
    lecture_id: Optional[int]
    max_attempts: int
    status: PracticeStatus
    created_at: datetime
    updated_at: datetime
