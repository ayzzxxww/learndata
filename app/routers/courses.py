from fastapi import Depends
from app.dependencies import get_current_user, require_admin, authorize_resource
from typing import Optional

from fastapi import APIRouter, Query, Response, status

from app.schemas.common import Page, error_responses
from app.schemas.course import CourseCreate, CourseLevel, CourseOut, CourseStatus, CourseUpdate
from app.schemas.enrollment import LeaderboardEntry
from app.services import course_service, enrollment_service

# Synchronous handlers run blocking SQLAlchemy work in FastAPI's thread pool.
# Each service operation owns its transaction and session.
router = APIRouter(prefix="/courses", tags=["Courses"])


@router.post("", dependencies=[Depends(require_admin)], response_model=CourseOut, status_code=status.HTTP_201_CREATED,
             responses=error_responses(409), summary="Create a course (starts as draft)")
def create_course(payload: CourseCreate):
    return course_service.create_course(payload.model_dump())


@router.get("", dependencies=[Depends(get_current_user)], response_model=Page[CourseOut], summary="List courses with filters")
def list_courses(
    status_filter: Optional[CourseStatus] = Query(None, alias="status"),
    level: Optional[CourseLevel] = None,
    tag: Optional[str] = Query(None, description="Exact tag, e.g. pandas"),
    search: Optional[str] = Query(None, description="Search in title and description"),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
):
    return course_service.list_courses(status_filter, level, tag, search, skip, limit)


@router.get("/{course_id}", dependencies=[Depends(get_current_user)], response_model=CourseOut, responses=error_responses(404))
def get_course(course_id: int):
    return course_service.get_course(course_id)


@router.patch("/{course_id}", dependencies=[Depends(require_admin)], response_model=CourseOut, responses=error_responses(404, 409))
def update_course(course_id: int, payload: CourseUpdate):
    return course_service.update_course(course_id, payload.model_dump(exclude_unset=True))


@router.delete("/{course_id}", dependencies=[Depends(require_admin)], status_code=status.HTTP_204_NO_CONTENT,
               responses=error_responses(404, 409),
               summary="Delete a course (only if nobody is enrolled)")
def delete_course(course_id: int):
    course_service.delete_course(course_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/{course_id}/publish", dependencies=[Depends(require_admin)], response_model=CourseOut,
             responses=error_responses(404, 409, 422),
             summary="Publish a draft course (needs at least one published lecture)")
def publish_course(course_id: int):
    return course_service.publish_course(course_id)


@router.post("/{course_id}/archive", dependencies=[Depends(require_admin)], response_model=CourseOut,
             responses=error_responses(404, 409),
             summary="Archive a published course")
def archive_course(course_id: int):
    return course_service.archive_course(course_id)


@router.get("/{course_id}/leaderboard", dependencies=[Depends(get_current_user)], response_model=list[LeaderboardEntry],
            responses=error_responses(404), summary="Top learners by earned practice points")
def course_leaderboard(course_id: int, limit: int = Query(10, ge=1, le=100)):
    return enrollment_service.leaderboard(course_id, limit)
