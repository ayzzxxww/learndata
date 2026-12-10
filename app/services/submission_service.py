"""Practice workflow: submitting work and grading it."""
from typing import Optional

from app.core.exceptions import BusinessRuleError, ConflictError, NotFoundError
from app.core.utils import paginate, utcnow
from app import repositories as repo
from app.database import transactional
from app.services import enrollment_service, practice_service


def _view(submission: dict) -> dict:
    practice = repo.practices.get(submission["practice_id"])
    return {
        **submission,
        "practice_title": practice["title"] if practice else None,
        "max_points": practice["max_points"] if practice else None,
    }


@transactional
def get_submission_record(submission_id: int) -> dict:
    submission = repo.submissions.get(submission_id)
    if submission is None:
        raise NotFoundError(f"Submission {submission_id} not found")
    return submission


@transactional
def submit(enrollment_id: int, data: dict) -> dict:
    enrollment = enrollment_service.get_enrollment_record(enrollment_id)
    if enrollment["status"] != "active":
        raise ConflictError("This enrollment is completed; no more submissions are accepted")

    practice = practice_service.find_practice(data["practice_id"])
    if practice["course_id"] != enrollment["course_id"]:
        raise BusinessRuleError("This practice does not belong to the enrolled course")
    if practice["status"] != "published":
        raise ConflictError("Submissions are only accepted for published practices")

    # Prerequisite: the linked lecture must be completed first.
    lecture_id = practice["lecture_id"]
    if lecture_id is not None and lecture_id not in enrollment["completed_lectures"]:
        lecture = repo.lectures.get(lecture_id)
        title = lecture["title"] if lecture else f"#{lecture_id}"
        raise ConflictError(f"Complete the lecture '{title}' before submitting to this practice")

    previous = [
        s for s in repo.submissions.all()
        if s["enrollment_id"] == enrollment_id and s["practice_id"] == practice["id"]
    ]
    if any(s["status"] == "submitted" for s in previous):
        raise ConflictError("A previous submission is still waiting to be graded")
    if len(previous) >= practice["max_attempts"]:
        raise ConflictError(
            f"Attempt limit reached ({len(previous)} of {practice['max_attempts']} attempts used)"
        )

    submission = {
        "enrollment_id": enrollment_id,
        "student_id": enrollment["student_id"],
        "course_id": enrollment["course_id"],
        "practice_id": practice["id"],
        "attempt": len(previous) + 1,
        "answer": data["answer"],
        "notebook_url": data.get("notebook_url"),
        "status": "submitted",
        "score": None,
        "feedback": None,
        "submitted_at": utcnow(),
        "graded_at": None,
    }
    submission = repo.submissions.create(submission)
    return _view(submission)


@transactional
def get_submission(submission_id: int) -> dict:
    return _view(get_submission_record(submission_id))


@transactional
def list_submissions(
    enrollment_id: Optional[int] = None,
    practice_id: Optional[int] = None,
    student_id: Optional[int] = None,
    status: Optional[str] = None,
    skip: int = 0,
    limit: int = 20,
) -> dict:
    if enrollment_id is not None:
        enrollment_service.get_enrollment_record(enrollment_id)
    items = list(repo.submissions.all())
    if enrollment_id is not None:
        items = [s for s in items if s["enrollment_id"] == enrollment_id]
    if practice_id is not None:
        items = [s for s in items if s["practice_id"] == practice_id]
    if student_id is not None:
        items = [s for s in items if s["student_id"] == student_id]
    if status:
        items = [s for s in items if s["status"] == status]
    items.sort(key=lambda s: s["id"])
    return paginate(items, skip, limit, transform=_view)


@transactional
def grade_submission(submission_id: int, data: dict) -> dict:
    submission = get_submission_record(submission_id)
    if submission["status"] == "graded":
        raise ConflictError("This submission has already been graded")

    practice = repo.practices.get(submission["practice_id"])
    if data["score"] > practice["max_points"]:
        raise BusinessRuleError(
            f"Score {data['score']:g} exceeds the maximum of {practice['max_points']} points"
        )

    submission["score"] = data["score"]
    submission["feedback"] = data.get("feedback")
    submission["status"] = "graded"
    submission["graded_at"] = utcnow()
    return _view(submission)
