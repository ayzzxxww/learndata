from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.schemas.common import StrictModel, UpdateModel, normalize_tags

CourseLevel = Literal["beginner", "intermediate", "advanced"]
CourseStatus = Literal["draft", "published", "archived"]


class CourseCreate(StrictModel):
    title: str = Field(min_length=3, max_length=100)
    description: str = Field(default="", max_length=1000)
    level: CourseLevel = "beginner"
    tags: list[str] = Field(default_factory=list, max_length=10)

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "title": "Data Wrangling with pandas",
                "description": "Load, clean, reshape and aggregate real-world data.",
                "level": "beginner",
                "tags": ["python", "pandas", "data-cleaning"],
            }
        }
    )

    @field_validator("tags")
    @classmethod
    def _tags(cls, value):
        return normalize_tags(value)


class CourseUpdate(UpdateModel):
    title: Optional[str] = Field(default=None, min_length=3, max_length=100)
    description: Optional[str] = Field(default=None, max_length=1000)
    level: Optional[CourseLevel] = None
    tags: Optional[list[str]] = Field(default=None, max_length=10)

    model_config = ConfigDict(
        json_schema_extra={"example": {"description": "Updated course description."}}
    )

    @field_validator("tags")
    @classmethod
    def _tags(cls, value):
        return normalize_tags(value)


class CourseOut(BaseModel):
    id: int
    title: str
    description: str
    level: CourseLevel
    tags: list[str]
    status: CourseStatus
    created_at: datetime
    updated_at: datetime
    lecture_count: int
    published_lecture_count: int
    practice_count: int
    enrollment_count: int
