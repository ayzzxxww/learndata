from typing import Optional

from app.core.exceptions import BusinessRuleError, ConflictError, NotFoundError
from app.core.utils import paginate, utcnow
from app import repositories as repo
from app.database import transactional
from app.services import course_service

MIN_CONTENT_LENGTH = 20  # a lecture needs real content before it can be published


@transactional
def get_lecture_record(course_id: int, lecture_id: int) -> dict:
    course_service.get_course_record(course_id)
    lecture = repo.lectures.get(lecture_id)
    if lecture is None or lecture["course_id"] != course_id:
        raise NotFoundError(f"Lecture {lecture_id} not found in course {course_id}")
    return lecture


def _course_lectures(course_id: int) -> list:
    return [l for l in repo.lectures.all() if l["course_id"] == course_id]


def _ensure_order_free(course_id: int, order: int, exclude_id: Optional[int] = None) -> None:
    for lecture in _course_lectures(course_id):
        if lecture["id"] != exclude_id and lecture["order"] == order:
            raise ConflictError(
                f"Position {order} is already used by lecture '{lecture['title']}'"
            )


@transactional
def create_lecture(course_id: int, data: dict) -> dict:
    course = course_service.get_course_record(course_id)
    if course["status"] == "archived":
        raise ConflictError("Cannot add lectures to an archived course")

    order = data.get("order")
    if order is None:
        order = max((l["order"] for l in _course_lectures(course_id)), default=0) + 1
    else:
        _ensure_order_free(course_id, order)

    now = utcnow()
    lecture = {
        "course_id": course_id,
        "title": data["title"],
        "content": data["content"],
        "topics": data["topics"],
        "files": data.get("files", []),
        "order": order,
        "duration_minutes": data["duration_minutes"],
        "status": "draft",
        "created_at": now,
        "updated_at": now,
    }
    lecture = repo.lectures.create(lecture)
    return lecture


@transactional
def list_lectures(
    course_id: int,
    status: Optional[str] = None,
    topic: Optional[str] = None,
    search: Optional[str] = None,
    skip: int = 0,
    limit: int = 20,
) -> dict:
    course_service.get_course_record(course_id)
    items = _course_lectures(course_id)
    if status:
        items = [l for l in items if l["status"] == status]
    if topic:
        topic = topic.strip().lower()
        items = [l for l in items if topic in l["topics"]]
    if search:
        needle = search.strip().lower()
        items = [
            l for l in items
            if needle in l["title"].lower() or needle in l["content"].lower()
        ]
    items.sort(key=lambda l: l["order"])
    return paginate(items, skip, limit)


@transactional
def update_lecture(course_id: int, lecture_id: int, changes: dict) -> dict:
    lecture = get_lecture_record(course_id, lecture_id)
    if lecture["status"] == "archived":
        raise ConflictError("Archived lectures cannot be edited")
    if "order" in changes:
        _ensure_order_free(course_id, changes["order"], exclude_id=lecture_id)
    if (
        lecture["status"] == "published"
        and "content" in changes
        and len(changes["content"].strip()) < MIN_CONTENT_LENGTH
    ):
        raise BusinessRuleError(
            f"A published lecture must keep at least {MIN_CONTENT_LENGTH} characters of content"
        )
    lecture.update(changes)
    lecture["updated_at"] = utcnow()
    return lecture


@transactional
def delete_lecture(course_id: int, lecture_id: int) -> None:
    get_lecture_record(course_id, lecture_id)
    if any(lecture_id in e["completed_lectures"] for e in repo.enrollments.all()):
        raise ConflictError(
            "Learners have already completed this lecture; archive it instead of deleting"
        )
    linked = [p for p in repo.practices.all() if p["lecture_id"] == lecture_id]
    if linked:
        raise ConflictError(
            f"{len(linked)} practice(s) are linked to this lecture; unlink or delete them first"
        )
    repo.lectures.delete(lecture_id)


@transactional
def publish_lecture(course_id: int, lecture_id: int) -> dict:
    lecture = get_lecture_record(course_id, lecture_id)
    course = course_service.get_course_record(course_id)
    if course["status"] == "archived":
        raise ConflictError("Cannot publish lectures in an archived course")
    if lecture["status"] != "draft":
        raise ConflictError(
            f"Only draft lectures can be published (current status: {lecture['status']})"
        )
    if len(lecture["content"].strip()) < MIN_CONTENT_LENGTH:
        raise BusinessRuleError(
            f"A lecture needs at least {MIN_CONTENT_LENGTH} characters of content to be published"
        )
    lecture["status"] = "published"
    lecture["updated_at"] = utcnow()
    return lecture


@transactional
def archive_lecture(course_id: int, lecture_id: int) -> dict:
    lecture = get_lecture_record(course_id, lecture_id)
    if lecture["status"] != "published":
        raise ConflictError(
            f"Only published lectures can be archived (current status: {lecture['status']})"
        )
    blocking = [
        p for p in repo.practices.all()
        if p["lecture_id"] == lecture_id and p["status"] == "published"
    ]
    if blocking:
        raise ConflictError(
            f"{len(blocking)} published practice(s) depend on this lecture; archive or unlink them first"
        )
    lecture["status"] = "archived"
    lecture["updated_at"] = utcnow()
    return lecture
