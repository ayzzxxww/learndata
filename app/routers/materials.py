from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse

from app.dependencies import get_current_user
from app.services import lecture_service, practice_service

router = APIRouter(
    prefix="/courses/{course_id}",
    dependencies=[Depends(get_current_user)],
    tags=["Materials"],
)
MATERIALS = Path(__file__).resolve().parents[2] / "materials"


def attachment(reference: str):
    if not reference.startswith("materials/"):
        raise HTTPException(404, "Material not found")
    path = (MATERIALS / reference.removeprefix("materials/")).resolve()
    if not path.is_relative_to(MATERIALS) or not path.is_file():
        raise HTTPException(404, "Material not found")
    return FileResponse(path, filename=path.name, media_type="application/octet-stream")


@router.get("/lectures/{lecture_id}/files/{index}")
def lecture_file(course_id: int, lecture_id: int, index: int):
    files = lecture_service.get_lecture_record(course_id, lecture_id)["files"]
    if not 0 <= index < len(files):
        raise HTTPException(404, "Material not found")
    return attachment(files[index])


@router.get("/practices/{practice_id}/dataset")
def practice_dataset(course_id: int, practice_id: int):
    practice = practice_service.get_practice_record(course_id, practice_id)
    return attachment(practice["dataset"] or "")
