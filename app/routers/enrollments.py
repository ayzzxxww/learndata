from fastapi import Depends
from app.dependencies import get_current_user, require_admin, authorize_resource
from typing import Optional

from fastapi import APIRouter, Query, Response, status

from app.schemas.common import Page, error_responses
from app.schemas.enrollment import (
    EnrollmentCreate,
    EnrollmentOut,
    EnrollmentStatus,
    LectureCompletionOut,
    ProgressOut,
)
from app.services import enrollment_service

router = APIRouter(prefix="/enrollments", tags=["Enrollments & Progress"])


@router.post("", dependencies=[Depends(authorize_resource)], response_model=EnrollmentOut, status_code=status.HTTP_201_CREATED,
             responses=error_responses(404, 409),
             summary="Enroll a student in a published course")
def enroll(payload: EnrollmentCreate):
    return enrollment_service.enroll(payload.model_dump())


@router.get("", dependencies=[Depends(authorize_resource)], response_model=Page[EnrollmentOut], summary="List enrollments with filters")
def list_enrollments(
    student_id: Optional[int] = Query(None, ge=1),
    course_id: Optional[int] = Query(None, ge=1),
    status_filter: Optional[EnrollmentStatus] = Query(None, alias="status"),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    user=Depends(get_current_user),
):
    if user["role"] != "admin":
        student_id = user["student_id"]
    return enrollment_service.list_enrollments(student_id, course_id, status_filter, skip, limit)


@router.get("/{enrollment_id}", dependencies=[Depends(authorize_resource)], response_model=EnrollmentOut, responses=error_responses(404))
def get_enrollment(enrollment_id: int):
    return enrollment_service.get_enrollment(enrollment_id)


@router.delete("/{enrollment_id}", dependencies=[Depends(authorize_resource)], status_code=status.HTTP_204_NO_CONTENT,
               responses=error_responses(404, 409),
               summary="Withdraw from a course (also removes the learner's submissions)")
def withdraw(enrollment_id: int):
    enrollment_service.withdraw(enrollment_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/{enrollment_id}/lectures/{lecture_id}/complete", dependencies=[Depends(authorize_resource)],
             response_model=LectureCompletionOut, responses=error_responses(404, 409),
             summary="Mark a lecture as completed (lectures must be taken in order)")
def complete_lecture(enrollment_id: int, lecture_id: int):
    return enrollment_service.complete_lecture(enrollment_id, lecture_id)


@router.get("/{enrollment_id}/progress", dependencies=[Depends(authorize_resource)], response_model=ProgressOut,
            responses=error_responses(404),
            summary="Lecture and practice progress, plus what still blocks completion")
def get_progress(enrollment_id: int):
    return enrollment_service.get_progress(enrollment_id)


@router.post("/{enrollment_id}/complete", dependencies=[Depends(authorize_resource)], response_model=EnrollmentOut,
             responses=error_responses(404, 409, 422),
             summary="Finish the course (all lectures done, all practices graded, score >= 60%)")
def complete_course(enrollment_id: int):
    return enrollment_service.complete_course(enrollment_id)
