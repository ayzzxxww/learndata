from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.schemas.common import StrictModel, UpdateModel

EMAIL_PATTERN = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"


class StudentCreate(StrictModel):
    name: str = Field(min_length=2, max_length=60)
    email: str = Field(max_length=120, pattern=EMAIL_PATTERN)

    model_config = ConfigDict(
        json_schema_extra={"example": {"name": "Alex Johnson", "email": "alex@example.com"}}
    )

    @field_validator("email")
    @classmethod
    def _lower_email(cls, value):
        return value.lower()


class StudentUpdate(UpdateModel):
    name: Optional[str] = Field(default=None, min_length=2, max_length=60)
    email: Optional[str] = Field(default=None, max_length=120, pattern=EMAIL_PATTERN)

    model_config = ConfigDict(json_schema_extra={"example": {"name": "Alex J. Johnson"}})

    @field_validator("email")
    @classmethod
    def _lower_email(cls, value):
        return value.lower() if value is not None else value


class StudentOut(BaseModel):
    id: int
    name: str
    email: str
    created_at: datetime
    enrollment_count: int
