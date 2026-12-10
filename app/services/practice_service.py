from typing import Optional

from app.core.exceptions import BusinessRuleError, ConflictError, NotFoundError
from app.core.utils import paginate, utcnow
from app import repositories as repo
from app.database import transactional
from app.services import course_service


@transactional
def find_practice(practice_id: int) -> dict:
    practice = repo.practices.get(practice_id)
    if practice is None:
        raise NotFoundError(f"Practice {practice_id} not found")
    return practice


@transactional
def get_practice_record(course_id: int, practice_id: int) -> dict:
    course_service.get_course_record(course_id)
    practice = repo.practices.get(practice_id)
    if practice is None or practice["course_id"] != course_id:
        raise NotFoundError(f"Practice {practice_id} not found in course {course_id}")
    return practice


def _check_lecture_link(course_id: int, lecture_id: int) -> dict:
    lecture = repo.lectures.get(lecture_id)
    if lecture is None:
        raise NotFoundError(f"Lecture {lecture_id} not found")
    if lecture["course_id"] != course_id:
        raise BusinessRuleError(f"Lecture {lecture_id} does not belong to course {course_id}")
    return lecture


def _ensure_unique_title(course_id: int, title: str, exclude_id: Optional[int] = None) -> None:
    for practice in repo.practices.all():
        if (
            practice["course_id"] == course_id
            and practice["id"] != exclude_id
            and practice["title"].lower() == title.lower()
        ):
            raise ConflictError(f"A practice titled '{practice['title']}' already exists in this course")


def _has_submissions(practice_id: int) -> bool:
    return any(s["practice_id"] == practice_id for s in repo.submissions.all())


@transactional
def create_practice(course_id: int, data: dict) -> dict:
    course = course_service.get_course_record(course_id)
    if course["status"] == "archived":
        raise ConflictError("Cannot add practices to an archived course")
    _ensure_unique_title(course_id, data["title"])
    if data.get("lecture_id") is not None:
        _check_lecture_link(course_id, data["lecture_id"])

    now = utcnow()
    practice = {
        "course_id": course_id,
        "title": data["title"],
        "description": data["description"],
        "difficulty": data["difficulty"],
        "max_points": data["max_points"],
        "tasks": data["tasks"],
        "dataset": data.get("dataset"),
        "lecture_id": data.get("lecture_id"),
        "max_attempts": data["max_attempts"],
        "status": "draft",
        "created_at": now,
        "updated_at": now,
    }
    practice = repo.practices.create(practice)
    return practice


@transactional
def list_practices(
    course_id: int,
    difficulty: Optional[str] = None,
    status: Optional[str] = None,
    lecture_id: Optional[int] = None,
    search: Optional[str] = None,
    skip: int = 0,
    limit: int = 20,
) -> dict:
    course_service.get_course_record(course_id)
    items = [p for p in repo.practices.all() if p["course_id"] == course_id]
    if difficulty:
        items = [p for p in items if p["difficulty"] == difficulty]
    if status:
        items = [p for p in items if p["status"] == status]
    if lecture_id is not None:
        items = [p for p in items if p["lecture_id"] == lecture_id]
    if search:
        needle = search.strip().lower()
        items = [
            p for p in items
            if needle in p["title"].lower() or needle in p["description"].lower()
        ]
    items.sort(key=lambda p: p["id"])
    return paginate(items, skip, limit)


@transactional
def update_practice(course_id: int, practice_id: int, changes: dict) -> dict:
    practice = get_practice_record(course_id, practice_id)
    if practice["status"] == "archived":
        raise ConflictError("Archived practices cannot be edited")
    if "title" in changes:
        _ensure_unique_title(course_id, changes["title"], exclude_id=practice_id)
    if changes.get("lecture_id") is not None:
        linked = _check_lecture_link(course_id, changes["lecture_id"])
        if practice["status"] == "published" and linked["status"] != "published":
            raise BusinessRuleError("A published practice must link to a published lecture")
    if (
        "max_points" in changes
        and changes["max_points"] != practice["max_points"]
        and _has_submissions(practice_id)
    ):
        raise ConflictError("max_points cannot change after learners have submitted work")
    practice.update(changes)
    practice["updated_at"] = utcnow()
    return practice


@transactional
def delete_practice(course_id: int, practice_id: int) -> None:
    get_practice_record(course_id, practice_id)
    if _has_submissions(practice_id):
        raise ConflictError("Practice has submissions and cannot be deleted; archive it instead")
    repo.practices.delete(practice_id)


@transactional
def publish_practice(course_id: int, practice_id: int) -> dict:
    practice = get_practice_record(course_id, practice_id)
    course = course_service.get_course_record(course_id)
    if course["status"] == "archived":
        raise ConflictError("Cannot publish practices in an archived course")
    if practice["status"] != "draft":
        raise ConflictError(
            f"Only draft practices can be published (current status: {practice['status']})"
        )
    if practice["lecture_id"] is not None:
        lecture = repo.lectures.get(practice["lecture_id"])
        if lecture is None or lecture["status"] != "published":
            raise BusinessRuleError("The linked lecture must be published before the practice")
    practice["status"] = "published"
    practice["updated_at"] = utcnow()
    return practice


@transactional
def archive_practice(course_id: int, practice_id: int) -> dict:
    practice = get_practice_record(course_id, practice_id)
    if practice["status"] != "published":
        raise ConflictError(
            f"Only published practices can be archived (current status: {practice['status']})"
        )
    practice["status"] = "archived"
    practice["updated_at"] = utcnow()
    return practice
