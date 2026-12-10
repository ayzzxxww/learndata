from fastapi import Depends
from app.dependencies import get_current_user, require_admin, authorize_resource
from typing import Optional

from fastapi import APIRouter, Query, status

from app.schemas.common import Page, error_responses
from app.schemas.submission import (
    GradeSubmission,
    SubmissionCreate,
    SubmissionOut,
    SubmissionStatus,
)
from app.services import submission_service

router = APIRouter(tags=["Practice Submissions"])


@router.post("/enrollments/{enrollment_id}/submissions", dependencies=[Depends(authorize_resource)], response_model=SubmissionOut,
             status_code=status.HTTP_201_CREATED, responses=error_responses(404, 409, 422),
             summary="Submit work for a practice")
def submit_practice(enrollment_id: int, payload: SubmissionCreate):
    return submission_service.submit(enrollment_id, payload.model_dump())


@router.get("/enrollments/{enrollment_id}/submissions", dependencies=[Depends(authorize_resource)], response_model=Page[SubmissionOut],
            responses=error_responses(404), summary="List one learner's submissions")
def list_enrollment_submissions(
    enrollment_id: int,
    practice_id: Optional[int] = Query(None, ge=1),
    status_filter: Optional[SubmissionStatus] = Query(None, alias="status"),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
):
    return submission_service.list_submissions(
        enrollment_id=enrollment_id, practice_id=practice_id,
        status=status_filter, skip=skip, limit=limit,
    )


@router.get("/submissions", dependencies=[Depends(authorize_resource)], response_model=Page[SubmissionOut],
            summary="List all submissions (e.g. status=submitted for the grading queue)")
def list_submissions(
    practice_id: Optional[int] = Query(None, ge=1),
    student_id: Optional[int] = Query(None, ge=1),
    status_filter: Optional[SubmissionStatus] = Query(None, alias="status"),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    user=Depends(get_current_user),
):
    if user["role"] != "admin":
        student_id = user["student_id"]
    return submission_service.list_submissions(
        practice_id=practice_id, student_id=student_id,
        status=status_filter, skip=skip, limit=limit,
    )


@router.get("/submissions/{submission_id}", dependencies=[Depends(authorize_resource)], response_model=SubmissionOut,
            responses=error_responses(404))
def get_submission(submission_id: int):
    return submission_service.get_submission(submission_id)


@router.patch("/submissions/{submission_id}/grade", dependencies=[Depends(authorize_resource)], response_model=SubmissionOut,
              responses=error_responses(404, 409, 422),
              summary="Grade a submission (score cannot exceed the practice's max points)")
def grade_submission(submission_id: int, payload: GradeSubmission):
    return submission_service.grade_submission(submission_id, payload.model_dump())
