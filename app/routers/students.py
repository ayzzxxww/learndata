from fastapi import Depends
from app.dependencies import get_current_user, require_admin, authorize_resource
from typing import Optional

from fastapi import APIRouter, Query, Response, status

from app.schemas.common import Page, error_responses
from app.schemas.student import StudentCreate, StudentOut, StudentUpdate
from app.services import student_service

router = APIRouter(prefix="/students", tags=["Students"])


@router.post("", dependencies=[Depends(authorize_resource)], response_model=StudentOut, status_code=status.HTTP_201_CREATED,
             responses=error_responses(409), summary="Register a student")
def create_student(payload: StudentCreate):
    return student_service.create_student(payload.model_dump())


@router.get("", dependencies=[Depends(authorize_resource)], response_model=Page[StudentOut], summary="List students")
def list_students(
    search: Optional[str] = Query(None, description="Search in name and email"),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
):
    return student_service.list_students(search, skip, limit)


@router.get("/{student_id}", dependencies=[Depends(authorize_resource)], response_model=StudentOut, responses=error_responses(404))
def get_student(student_id: int):
    return student_service.get_student(student_id)


@router.patch("/{student_id}", dependencies=[Depends(authorize_resource)], response_model=StudentOut, responses=error_responses(404, 409))
def update_student(student_id: int, payload: StudentUpdate):
    return student_service.update_student(student_id, payload.model_dump(exclude_unset=True))


@router.delete("/{student_id}", dependencies=[Depends(authorize_resource)], status_code=status.HTTP_204_NO_CONTENT,
               responses=error_responses(404, 409),
               summary="Delete a student (only if not enrolled anywhere)")
def delete_student(student_id: int):
    student_service.delete_student(student_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
