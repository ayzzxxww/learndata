"""Enrollment workflow: enrolling, lecture progress, course completion, leaderboard."""
from typing import Optional

from app.core.exceptions import BusinessRuleError, ConflictError, NotFoundError
from app.core.utils import paginate, utcnow
from app import repositories as repo
from app.database import transactional
from app.models import LectureCompletion
from app.services import course_service, student_service

PASS_PERCENT = 60.0


# ---------------------------------------------------------------- helpers
@transactional
def get_enrollment_record(enrollment_id: int) -> dict:
    enrollment = repo.enrollments.get(enrollment_id)
    if enrollment is None:
        raise NotFoundError(f"Enrollment {enrollment_id} not found")
    return enrollment


def _view(enrollment: dict) -> dict:
    return {
        **enrollment,
        "completed_lecture_ids": sorted(enrollment["completed_lectures"]),
    }


def _published_lectures(course_id: int) -> list:
    lectures = [
        l for l in repo.lectures.all()
        if l["course_id"] == course_id and l["status"] == "published"
    ]
    return sorted(lectures, key=lambda l: l["order"])


def _published_practices(course_id: int) -> list:
    practices = [
        p for p in repo.practices.all()
        if p["course_id"] == course_id and p["status"] == "published"
    ]
    return sorted(practices, key=lambda p: p["id"])


def _pct(part: float, whole: float) -> float:
    return round(100 * part / whole, 1) if whole else 0.0


def grade_letter(percent: float) -> str:
    if percent >= 90:
        return "A"
    if percent >= 80:
        return "B"
    if percent >= 70:
        return "C"
    return "D"  # only reachable for passing scores (>= PASS_PERCENT)


# ------------------------------------------------------------ enrollments
@transactional
def enroll(data: dict) -> dict:
    student = student_service.get_student_record(data["student_id"])
    course = course_service.get_course_record(data["course_id"])
    if course["status"] != "published":
        raise ConflictError("Enrollment is only open for published courses")
    for existing in repo.enrollments.all():
        if existing["student_id"] == student["id"] and existing["course_id"] == course["id"]:
            raise ConflictError("Student is already enrolled in this course")

    enrollment = {
        "student_id": student["id"],
        "course_id": course["id"],
        "status": "active",
        "enrolled_at": utcnow(),
        "completed_at": None,
        "completed_lectures": {},  # {lecture_id: completed_at}
        "final_score": None,
        "final_grade": None,
    }
    enrollment = repo.enrollments.create(enrollment)
    return _view(enrollment)


@transactional
def get_enrollment(enrollment_id: int) -> dict:
    return _view(get_enrollment_record(enrollment_id))


@transactional
def list_enrollments(
    student_id: Optional[int] = None,
    course_id: Optional[int] = None,
    status: Optional[str] = None,
    skip: int = 0,
    limit: int = 20,
) -> dict:
    items = list(repo.enrollments.all())
    if student_id is not None:
        items = [e for e in items if e["student_id"] == student_id]
    if course_id is not None:
        items = [e for e in items if e["course_id"] == course_id]
    if status:
        items = [e for e in items if e["status"] == status]
    items.sort(key=lambda e: e["id"])
    return paginate(items, skip, limit, transform=_view)


@transactional
def withdraw(enrollment_id: int) -> None:
    enrollment = get_enrollment_record(enrollment_id)
    if enrollment["status"] == "completed":
        raise ConflictError("Completed enrollments are kept as a record and cannot be withdrawn")
    # Keep the data consistent: the learner's submissions go with the enrollment.
    for record in repo.submissions.all():
        if record["enrollment_id"] == enrollment_id:
            repo.submissions.delete(record["id"])
    repo.enrollments.delete(enrollment_id)


# ------------------------------------------------------- lecture progress
@transactional
def complete_lecture(enrollment_id: int, lecture_id: int) -> dict:
    enrollment = get_enrollment_record(enrollment_id)
    if enrollment["status"] != "active":
        raise ConflictError("This enrollment is already completed")

    lecture = repo.lectures.get(lecture_id)
    if lecture is None or lecture["course_id"] != enrollment["course_id"]:
        raise NotFoundError(f"Lecture {lecture_id} not found in course {enrollment['course_id']}")
    if lecture["status"] != "published":
        raise ConflictError("Only published lectures can be completed")
    if lecture_id in enrollment["completed_lectures"]:
        raise ConflictError("Lecture is already completed")

    # Lectures are taken in order: every earlier published lecture must be done first.
    for earlier in _published_lectures(enrollment["course_id"]):
        if earlier["order"] < lecture["order"] and earlier["id"] not in enrollment["completed_lectures"]:
            raise ConflictError(
                f"Complete lecture {earlier['order']} ('{earlier['title']}') first"
            )

    now = utcnow()
    enrollment.completions[lecture_id] = LectureCompletion(
        lecture_id=lecture_id, course_id=enrollment.course_id, completed_at=now
    )
    lectures = _published_lectures(enrollment["course_id"])
    done = sum(1 for l in lectures if l["id"] in enrollment["completed_lectures"])
    return {
        "enrollment_id": enrollment_id,
        "lecture_id": lecture_id,
        "lecture_title": lecture["title"],
        "completed_at": now,
        "lectures_completed": done,
        "lectures_total": len(lectures),
        "lectures_percent": _pct(done, len(lectures)),
    }


# --------------------------------------------------------------- progress
def compute_progress(enrollment: dict) -> dict:
    course_id = enrollment["course_id"]
    lectures = _published_lectures(course_id)
    practices = _published_practices(course_id)

    done_ids = set(enrollment["completed_lectures"])
    completed = [l for l in lectures if l["id"] in done_ids]
    next_lecture = next((l for l in lectures if l["id"] not in done_ids), None)

    best: dict = {}      # practice_id -> best graded score
    pending: set = set()  # practice ids with a submission waiting for grading
    for sub in repo.submissions.all():
        if sub["enrollment_id"] != enrollment["id"]:
            continue
        if sub["status"] == "graded":
            best[sub["practice_id"]] = max(best.get(sub["practice_id"], 0), sub["score"])
        else:
            pending.add(sub["practice_id"])

    possible = sum(p["max_points"] for p in practices)
    earned = round(sum(best[p["id"]] for p in practices if p["id"] in best), 2)
    graded = [p for p in practices if p["id"] in best]
    pending_count = sum(1 for p in practices if p["id"] in pending)

    blockers = [f"Lecture '{l['title']}' is not completed" for l in lectures if l["id"] not in done_ids]
    for p in practices:
        if p["id"] in pending:
            blockers.append(f"Practice '{p['title']}' is waiting to be graded")
        elif p["id"] not in best:
            blockers.append(f"Practice '{p['title']}' has no graded submission")

    items_total = len(lectures) + len(practices)
    return {
        "enrollment_id": enrollment["id"],
        "student_id": enrollment["student_id"],
        "course_id": course_id,
        "status": enrollment["status"],
        "lectures": {
            "total": len(lectures),
            "completed": len(completed),
            "percent": _pct(len(completed), len(lectures)),
            "next_lecture": (
                {"id": next_lecture["id"], "title": next_lecture["title"], "order": next_lecture["order"]}
                if next_lecture else None
            ),
        },
        "practices": {
            "total": len(practices),
            "graded": len(graded),
            "pending_grading": pending_count,
            "earned_points": earned,
            "possible_points": possible,
            "score_percent": round(100 * earned / possible, 1) if possible else 100.0,
        },
        "overall_percent": _pct(len(completed) + len(graded), items_total),
        "ready_to_complete": not blockers and enrollment["status"] == "active",
        "blockers": blockers,
    }


@transactional
def get_progress(enrollment_id: int) -> dict:
    return compute_progress(get_enrollment_record(enrollment_id))


@transactional
def complete_course(enrollment_id: int) -> dict:
    enrollment = get_enrollment_record(enrollment_id)
    if enrollment["status"] == "completed":
        raise ConflictError("This course is already completed")

    progress = compute_progress(enrollment)
    if progress["blockers"]:
        raise ConflictError("Course requirements are not met yet", details=progress["blockers"])

    score = progress["practices"]["score_percent"]
    if score < PASS_PERCENT:
        raise BusinessRuleError(
            f"Final score {score}% is below the passing score of {PASS_PERCENT:g}%. "
            "Resubmit practices to improve it (if attempts remain)."
        )

    enrollment["status"] = "completed"
    enrollment["completed_at"] = utcnow()
    enrollment["final_score"] = score
    enrollment["final_grade"] = grade_letter(score)
    return _view(enrollment)


# ------------------------------------------------------------ leaderboard
@transactional
def leaderboard(course_id: int, limit: int = 10) -> list:
    course_service.get_course_record(course_id)
    rows = []
    for enrollment in repo.enrollments.all():
        if enrollment["course_id"] != course_id:
            continue
        progress = compute_progress(enrollment)
        student = repo.students.get(enrollment["student_id"])
        rows.append(
            {
                "student_id": student["id"],
                "student_name": student["name"],
                "earned_points": progress["practices"]["earned_points"],
                "score_percent": progress["practices"]["score_percent"],
                "lectures_completed": progress["lectures"]["completed"],
                "status": enrollment["status"],
            }
        )
    rows.sort(key=lambda r: (-r["earned_points"], -r["lectures_completed"], r["student_name"]))
    for rank, row in enumerate(rows, start=1):
        row["rank"] = rank
    return rows[:limit]
