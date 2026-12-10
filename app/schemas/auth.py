from datetime import datetime
from pydantic import BaseModel, Field, SecretStr, field_validator
from app.schemas.common import StrictModel
from app.schemas.student import EMAIL_PATTERN

class Register(StrictModel):
    name: str = Field(min_length=2, max_length=60)
    email: str = Field(max_length=120, pattern=EMAIL_PATTERN)
    password: SecretStr = Field(min_length=8, max_length=128)

    @field_validator("email")
    @classmethod
    def normalize(cls, value):
        return value.lower()

class Login(StrictModel):
    email: str = Field(max_length=120, pattern=EMAIL_PATTERN)
    password: SecretStr = Field(min_length=1, max_length=128)

    @field_validator("email")
    @classmethod
    def normalize(cls, value):
        return value.lower()

class UserOut(BaseModel):
    id: int
    email: str
    role: str
    student_id: int
    created_at: datetime

class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int
