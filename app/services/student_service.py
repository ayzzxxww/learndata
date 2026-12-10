from typing import Optional

from app.core.exceptions import ConflictError, NotFoundError
from app.core.utils import paginate, utcnow
from app import repositories as repo
from app.database import transactional


@transactional
def get_student_record(student_id: int) -> dict:
    student = repo.students.get(student_id)
    if student is None:
        raise NotFoundError(f"Student {student_id} not found")
    return student


def _view(student: dict) -> dict:
    count = sum(1 for e in repo.enrollments.all() if e["student_id"] == student["id"])
    return {**student, "enrollment_count": count}


def _ensure_unique_email(email: str, exclude_id: Optional[int] = None) -> None:
    for student in repo.students.all():
        if student["id"] != exclude_id and student["email"] == email:
            raise ConflictError(f"A student with email '{email}' already exists")


@transactional
def create_student(data: dict) -> dict:
    _ensure_unique_email(data["email"])
    student = {
        "name": data["name"],
        "email": data["email"],
        "created_at": utcnow(),
    }
    student = repo.students.create(student)
    return _view(student)


@transactional
def get_student(student_id: int) -> dict:
    return _view(get_student_record(student_id))


@transactional
def list_students(search: Optional[str] = None, skip: int = 0, limit: int = 20) -> dict:
    items = list(repo.students.all())
    if search:
        needle = search.strip().lower()
        items = [s for s in items if needle in s["name"].lower() or needle in s["email"]]
    items.sort(key=lambda s: s["id"])
    return paginate(items, skip, limit, transform=_view)


@transactional
def update_student(student_id: int, changes: dict) -> dict:
    student = get_student_record(student_id)
    if "email" in changes:
        _ensure_unique_email(changes["email"], exclude_id=student_id)
    student.update(changes)
    return _view(student)


@transactional
def delete_student(student_id: int) -> None:
    get_student_record(student_id)
    enrolled = sum(1 for e in repo.enrollments.all() if e["student_id"] == student_id)
    if enrolled:
        raise ConflictError(
            f"Student has {enrolled} enrollment(s); withdraw them from their courses first"
        )
    repo.students.delete(student_id)
