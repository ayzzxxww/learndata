from fastapi import Depends
from app.dependencies import get_current_user, require_admin, authorize_resource
from typing import Optional

from fastapi import APIRouter, Query, Response, status

from app.schemas.common import Page, error_responses
from app.schemas.practice import (
    Difficulty,
    PracticeCreate,
    PracticeOut,
    PracticeStatus,
    PracticeUpdate,
)
from app.services import practice_service

router = APIRouter(prefix="/courses/{course_id}/practices", tags=["Practices"])


@router.post("", dependencies=[Depends(require_admin)], response_model=PracticeOut, status_code=status.HTTP_201_CREATED,
             responses=error_responses(404, 409, 422), summary="Add a practice (starts as draft)")
def create_practice(course_id: int, payload: PracticeCreate):
    return practice_service.create_practice(course_id, payload.model_dump())


@router.get("", dependencies=[Depends(get_current_user)], response_model=Page[PracticeOut], responses=error_responses(404),
            summary="List a course's practices with filters")
def list_practices(
    course_id: int,
    difficulty: Optional[Difficulty] = None,
    status_filter: Optional[PracticeStatus] = Query(None, alias="status"),
    lecture_id: Optional[int] = Query(None, ge=1, description="Only practices linked to this lecture"),
    search: Optional[str] = Query(None, description="Search in title and description"),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
):
    return practice_service.list_practices(
        course_id, difficulty, status_filter, lecture_id, search, skip, limit
    )


@router.get("/{practice_id}", dependencies=[Depends(get_current_user)], response_model=PracticeOut, responses=error_responses(404))
def get_practice(course_id: int, practice_id: int):
    return practice_service.get_practice_record(course_id, practice_id)


@router.patch("/{practice_id}", dependencies=[Depends(require_admin)], response_model=PracticeOut, responses=error_responses(404, 409, 422))
def update_practice(course_id: int, practice_id: int, payload: PracticeUpdate):
    return practice_service.update_practice(
        course_id, practice_id, payload.model_dump(exclude_unset=True)
    )


@router.delete("/{practice_id}", dependencies=[Depends(require_admin)], status_code=status.HTTP_204_NO_CONTENT,
               responses=error_responses(404, 409),
               summary="Delete a practice (only if it has no submissions)")
def delete_practice(course_id: int, practice_id: int):
    practice_service.delete_practice(course_id, practice_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/{practice_id}/publish", dependencies=[Depends(require_admin)], response_model=PracticeOut,
             responses=error_responses(404, 409, 422),
             summary="Publish a draft practice (its linked lecture must be published)")
def publish_practice(course_id: int, practice_id: int):
    return practice_service.publish_practice(course_id, practice_id)


@router.post("/{practice_id}/archive", dependencies=[Depends(require_admin)], response_model=PracticeOut,
             responses=error_responses(404, 409))
def archive_practice(course_id: int, practice_id: int):
    return practice_service.archive_practice(course_id, practice_id)
