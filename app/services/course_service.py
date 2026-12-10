from typing import Optional

from app.core.exceptions import BusinessRuleError, ConflictError, NotFoundError
from app.core.utils import paginate, utcnow
from app import repositories as repo
from app.database import transactional


@transactional
def get_course_record(course_id: int) -> dict:
    course = repo.courses.get(course_id)
    if course is None:
        raise NotFoundError(f"Course {course_id} not found")
    return course


def _view(course: dict) -> dict:
    cid = course["id"]
    lectures = [l for l in repo.lectures.all() if l["course_id"] == cid]
    return {
        **course,
        "lecture_count": len(lectures),
        "published_lecture_count": sum(1 for l in lectures if l["status"] == "published"),
        "practice_count": sum(1 for p in repo.practices.all() if p["course_id"] == cid),
        "enrollment_count": sum(1 for e in repo.enrollments.all() if e["course_id"] == cid),
    }


def _ensure_unique_title(title: str, exclude_id: Optional[int] = None) -> None:
    for course in repo.courses.all():
        if course["id"] != exclude_id and course["title"].lower() == title.lower():
            raise ConflictError(f"A course titled '{course['title']}' already exists")


@transactional
def create_course(data: dict) -> dict:
    _ensure_unique_title(data["title"])
    now = utcnow()
    course = {
        "title": data["title"],
        "description": data["description"],
        "level": data["level"],
        "tags": data["tags"],
        "status": "draft",
        "created_at": now,
        "updated_at": now,
    }
    course = repo.courses.create(course)
    return _view(course)


@transactional
def get_course(course_id: int) -> dict:
    return _view(get_course_record(course_id))


@transactional
def list_courses(
    status: Optional[str] = None,
    level: Optional[str] = None,
    tag: Optional[str] = None,
    search: Optional[str] = None,
    skip: int = 0,
    limit: int = 20,
) -> dict:
    items = list(repo.courses.all())
    if status:
        items = [c for c in items if c["status"] == status]
    if level:
        items = [c for c in items if c["level"] == level]
    if tag:
        tag = tag.strip().lower()
        items = [c for c in items if tag in c["tags"]]
    if search:
        needle = search.strip().lower()
        items = [
            c for c in items
            if needle in c["title"].lower() or needle in c["description"].lower()
        ]
    items.sort(key=lambda c: c["id"])
    return paginate(items, skip, limit, transform=_view)


@transactional
def update_course(course_id: int, changes: dict) -> dict:
    course = get_course_record(course_id)
    if course["status"] == "archived":
        raise ConflictError("Archived courses cannot be edited")
    if "title" in changes:
        _ensure_unique_title(changes["title"], exclude_id=course_id)
    course.update(changes)
    course["updated_at"] = utcnow()
    return _view(course)


@transactional
def delete_course(course_id: int) -> None:
    get_course_record(course_id)
    enrolled = sum(1 for e in repo.enrollments.all() if e["course_id"] == course_id)
    if enrolled:
        raise ConflictError(
            f"Course has {enrolled} enrollment(s) and cannot be deleted; archive it instead"
        )
    # No learners yet, so it is safe to remove the course content with it.
    for table in (repo.practices, repo.lectures):
        for record in table.all():
            if record["course_id"] == course_id:
                table.delete(record["id"])
    repo.courses.delete(course_id)


@transactional
def publish_course(course_id: int) -> dict:
    course = get_course_record(course_id)
    if course["status"] != "draft":
        raise ConflictError(
            f"Only draft courses can be published (current status: {course['status']})"
        )
    has_published_lecture = any(
        l["course_id"] == course_id and l["status"] == "published"
        for l in repo.lectures.all()
    )
    if not has_published_lecture:
        raise BusinessRuleError(
            "A course needs at least one published lecture before it can be published"
        )
    course["status"] = "published"
    course["updated_at"] = utcnow()
    return _view(course)


@transactional
def archive_course(course_id: int) -> dict:
    course = get_course_record(course_id)
    if course["status"] != "published":
        raise ConflictError(
            f"Only published courses can be archived (current status: {course['status']})"
        )
    course["status"] = "archived"
    course["updated_at"] = utcnow()
    return _view(course)
