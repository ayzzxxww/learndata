from datetime import datetime
from typing import Annotated, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.schemas.common import StrictModel, UpdateModel, normalize_tags

MaterialPath = Annotated[str, Field(min_length=1, max_length=500, pattern=r"^materials/[^\\]+$")]

LectureStatus = Literal["draft", "published", "archived"]


class LectureCreate(StrictModel):
    title: str = Field(min_length=3, max_length=120)
    content: str = Field(default="", max_length=50000, description="Lecture text (Markdown)")
    files: list[MaterialPath] = Field(default_factory=list, max_length=30)
    topics: list[str] = Field(default_factory=list, max_length=15)
    order: Optional[int] = Field(
        default=None, ge=1, le=1000,
        description="Position in the course. If omitted, the lecture is added at the end.",
    )
    duration_minutes: int = Field(default=30, ge=1, le=480)

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "title": "Handling Missing Values",
                "content": "# Missing values\n\nDetect them with isna(), then drop or impute.",
                "topics": ["missing-data", "imputation"],
                "duration_minutes": 40,
            }
        }
    )

    @field_validator("topics")
    @classmethod
    def _topics(cls, value):
        return normalize_tags(value)


class LectureUpdate(UpdateModel):
    title: Optional[str] = Field(default=None, min_length=3, max_length=120)
    content: Optional[str] = Field(default=None, max_length=50000)
    files: Optional[list[MaterialPath]] = Field(default=None, max_length=30)
    topics: Optional[list[str]] = Field(default=None, max_length=15)
    order: Optional[int] = Field(default=None, ge=1, le=1000)
    duration_minutes: Optional[int] = Field(default=None, ge=1, le=480)

    model_config = ConfigDict(json_schema_extra={"example": {"duration_minutes": 45}})

    @field_validator("topics")
    @classmethod
    def _topics(cls, value):
        return normalize_tags(value)


class LectureOut(BaseModel):
    id: int
    course_id: int
    title: str
    content: str
    files: list[str]
    topics: list[str]
    order: int
    duration_minutes: int
    status: LectureStatus
    created_at: datetime
    updated_at: datetime
