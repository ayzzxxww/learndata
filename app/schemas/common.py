from typing import Any, ClassVar, Generic, Optional, TypeVar

from pydantic import BaseModel, ConfigDict, model_validator

T = TypeVar("T")


class StrictModel(BaseModel):
    """Base for request bodies: trims strings and rejects unknown fields."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class UpdateModel(StrictModel):
    """Base for PATCH bodies.

    - at least one field must be sent
    - a field that was sent cannot be null, unless it is listed in `nullable_fields`
    """

    nullable_fields: ClassVar[frozenset] = frozenset()

    @model_validator(mode="after")
    def _check_update(self):
        if not self.model_fields_set:
            raise ValueError("At least one field must be provided")
        for name in self.model_fields_set:
            if getattr(self, name) is None and name not in self.nullable_fields:
                raise ValueError(f"'{name}' cannot be null")
        return self


class Page(BaseModel, Generic[T]):
    items: list[T]
    total: int
    skip: int
    limit: int


class ErrorResponse(BaseModel):
    error: str
    message: str
    details: Optional[Any] = None


_ERROR_DESCRIPTIONS = {
    404: "Resource not found",
    409: "Conflict with the current state of the data",
    422: "Validation error or business-rule violation",
}


def error_responses(*codes: int) -> dict:
    """Documents error responses in Swagger with our JSON error shape."""
    return {
        code: {"model": ErrorResponse, "description": _ERROR_DESCRIPTIONS[code]}
        for code in codes
    }


def normalize_tags(tags: Optional[list]) -> Optional[list]:
    """Lower-case, trim, de-duplicate; each tag must be 1-30 characters."""
    if tags is None:
        return None
    cleaned: list = []
    for tag in tags:
        tag = tag.strip().lower()
        if not tag or len(tag) > 30:
            raise ValueError("each tag/topic must be 1-30 characters")
        if tag not in cleaned:
            cleaned.append(tag)
    return cleaned
