from fastapi import Depends
from app.dependencies import get_current_user, require_admin, authorize_resource
from typing import Optional

from fastapi import APIRouter, Query, Response, status

from app.schemas.common import Page, error_responses
from app.schemas.lecture import LectureCreate, LectureOut, LectureStatus, LectureUpdate
from app.services import lecture_service

router = APIRouter(prefix="/courses/{course_id}/lectures", tags=["Lectures"])


@router.post("", dependencies=[Depends(require_admin)], response_model=LectureOut, status_code=status.HTTP_201_CREATED,
             responses=error_responses(404, 409), summary="Add a lecture (starts as draft)")
def create_lecture(course_id: int, payload: LectureCreate):
    return lecture_service.create_lecture(course_id, payload.model_dump())


@router.get("", dependencies=[Depends(get_current_user)], response_model=Page[LectureOut], responses=error_responses(404),
            summary="List a course's lectures, ordered by position")
def list_lectures(
    course_id: int,
    status_filter: Optional[LectureStatus] = Query(None, alias="status"),
    topic: Optional[str] = Query(None, description="Exact topic, e.g. missing-data"),
    search: Optional[str] = Query(None, description="Search in title and content"),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
):
    return lecture_service.list_lectures(course_id, status_filter, topic, search, skip, limit)


@router.get("/{lecture_id}", dependencies=[Depends(get_current_user)], response_model=LectureOut, responses=error_responses(404))
def get_lecture(course_id: int, lecture_id: int):
    return lecture_service.get_lecture_record(course_id, lecture_id)


@router.patch("/{lecture_id}", dependencies=[Depends(require_admin)], response_model=LectureOut, responses=error_responses(404, 409, 422))
def update_lecture(course_id: int, lecture_id: int, payload: LectureUpdate):
    return lecture_service.update_lecture(course_id, lecture_id, payload.model_dump(exclude_unset=True))


@router.delete("/{lecture_id}", dependencies=[Depends(require_admin)], status_code=status.HTTP_204_NO_CONTENT,
               responses=error_responses(404, 409))
def delete_lecture(course_id: int, lecture_id: int):
    lecture_service.delete_lecture(course_id, lecture_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/{lecture_id}/publish", dependencies=[Depends(require_admin)], response_model=LectureOut,
             responses=error_responses(404, 409, 422),
             summary="Publish a draft lecture (needs real content)")
def publish_lecture(course_id: int, lecture_id: int):
    return lecture_service.publish_lecture(course_id, lecture_id)


@router.post("/{lecture_id}/archive", dependencies=[Depends(require_admin)], response_model=LectureOut,
             responses=error_responses(404, 409))
def archive_lecture(course_id: int, lecture_id: int):
    return lecture_service.archive_lecture(course_id, lecture_id)
