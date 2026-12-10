"""Business-logic tests. They call the service layer directly (no HTTP)."""
import pytest
from pydantic import ValidationError

from app.core.exceptions import BusinessRuleError, ConflictError, NotFoundError
from tests.storage_snapshot import db
from app.schemas.course import CourseCreate, CourseUpdate
from app.schemas.lecture import LectureCreate
from app.schemas.practice import PracticeCreate, PracticeUpdate
from app.schemas.student import StudentCreate
from app.schemas.submission import GradeSubmission, SubmissionCreate
from app.seed import seed_database
from app.services import (
    course_service,
    enrollment_service,
    lecture_service,
    practice_service,
    student_service,
    submission_service,
)

CONTENT = "Enough lecture content to publish."


# ------------------------------------------------------------- factories
def new_course(title="Test Course"):
    return course_service.create_course(CourseCreate(title=title).model_dump())


def new_lecture(course_id, title="Lecture", order=None, content=CONTENT):
    return lecture_service.create_lecture(
        course_id, LectureCreate(title=title, order=order, content=content).model_dump()
    )


def published_course(lecture_count=2, title="Published Course"):
    course = new_course(title)
    lectures = []
    for n in range(1, lecture_count + 1):
        lecture = new_lecture(course["id"], title=f"Lecture {n}")
        lecture_service.publish_lecture(course["id"], lecture["id"])
        lectures.append(lecture)
    course_service.publish_course(course["id"])
    return course, lectures


def new_practice(course_id, lecture_id=None, title="Practice", max_points=10, max_attempts=3):
    practice = practice_service.create_practice(
        course_id,
        PracticeCreate(
            title=title, tasks=["Do the task"], lecture_id=lecture_id,
            max_points=max_points, max_attempts=max_attempts,
        ).model_dump(),
    )
    return practice_service.publish_practice(course_id, practice["id"])


def new_student(name="Student One", email="one@example.com"):
    return student_service.create_student(StudentCreate(name=name, email=email).model_dump())


def enroll(student, course):
    return enrollment_service.enroll({"student_id": student["id"], "course_id": course["id"]})


def submit(enrollment, practice, answer="my answer"):
    return submission_service.submit(
        enrollment["id"], SubmissionCreate(practice_id=practice["id"], answer=answer).model_dump()
    )


def grade(submission, score):
    return submission_service.grade_submission(
        submission["id"], GradeSubmission(score=score).model_dump()
    )


# ---------------------------------------------------------------- schemas
def test_update_models_reject_empty_and_null():
    with pytest.raises(ValidationError):
        CourseUpdate()
    with pytest.raises(ValidationError):
        CourseUpdate(title=None)
    assert PracticeUpdate(lecture_id=None).model_fields_set == {"lecture_id"}


def test_create_models_reject_bad_input():
    with pytest.raises(ValidationError):
        CourseCreate(title="ab")  # too short
    with pytest.raises(ValidationError):
        CourseCreate(title="Valid title", unknown_field=1)  # extra field
    with pytest.raises(ValidationError):
        StudentCreate(name="Alex", email="not-an-email")
    with pytest.raises(ValidationError):
        PracticeCreate(title="Practice", tasks=[])  # needs at least one task
    with pytest.raises(ValidationError):
        SubmissionCreate(practice_id=1, answer="x", notebook_url="ftp://nope")


def test_tags_are_normalized():
    course = CourseCreate(title="Tagged", tags=[" Pandas ", "pandas", "SQL"])
    assert course.tags == ["pandas", "sql"]


# ---------------------------------------------------- course publishing
def test_course_needs_published_lecture_to_publish():
    course = new_course()
    with pytest.raises(BusinessRuleError):
        course_service.publish_course(course["id"])

    lecture = new_lecture(course["id"])
    with pytest.raises(BusinessRuleError):  # still only a draft lecture
        course_service.publish_course(course["id"])

    lecture_service.publish_lecture(course["id"], lecture["id"])
    published = course_service.publish_course(course["id"])
    assert published["status"] == "published"
    with pytest.raises(ConflictError):  # cannot publish twice
        course_service.publish_course(course["id"])


def test_duplicate_course_title_is_a_conflict():
    new_course("Same Title")
    with pytest.raises(ConflictError):
        new_course("same title")


def test_lecture_with_short_content_cannot_be_published():
    course = new_course()
    lecture = new_lecture(course["id"], content="too short")
    with pytest.raises(BusinessRuleError):
        lecture_service.publish_lecture(course["id"], lecture["id"])


def test_lecture_order_auto_increments_and_rejects_duplicates():
    course = new_course()
    first = new_lecture(course["id"], "First")
    second = new_lecture(course["id"], "Second")
    assert (first["order"], second["order"]) == (1, 2)
    with pytest.raises(ConflictError):
        new_lecture(course["id"], "Clash", order=1)
    with pytest.raises(ConflictError):
        lecture_service.update_lecture(course["id"], second["id"], {"order": 1})


def test_lecture_belongs_to_its_course():
    course_a, (lecture_a, _) = published_course(title="Course A")
    course_b = new_course("Course B")
    with pytest.raises(NotFoundError):
        lecture_service.get_lecture_record(course_b["id"], lecture_a["id"])
    with pytest.raises(NotFoundError):
        lecture_service.get_lecture_record(999, lecture_a["id"])


def test_practice_link_validation_and_publish_rule():
    course_a, (lecture_a, _) = published_course(title="Course A")
    course_b = new_course("Course B")
    with pytest.raises(NotFoundError):
        practice_service.create_practice(
            course_a["id"], PracticeCreate(title="Practice P", tasks=["t"], lecture_id=999).model_dump()
        )
    with pytest.raises(BusinessRuleError):  # lecture from another course
        practice_service.create_practice(
            course_b["id"], PracticeCreate(title="Practice P", tasks=["t"], lecture_id=lecture_a["id"]).model_dump()
        )

    draft_lecture = new_lecture(course_a["id"], "Draft lecture")
    practice = practice_service.create_practice(
        course_a["id"], PracticeCreate(title="Linked", tasks=["t"], lecture_id=draft_lecture["id"]).model_dump()
    )
    with pytest.raises(BusinessRuleError):  # linked lecture not published
        practice_service.publish_practice(course_a["id"], practice["id"])


def test_delete_rules():
    course, (lecture, _) = published_course()
    practice = new_practice(course["id"], lecture_id=lecture["id"])
    with pytest.raises(ConflictError):  # lecture is linked to a practice
        lecture_service.delete_lecture(course["id"], lecture["id"])

    student = new_student()
    enrollment = enroll(student, course)
    with pytest.raises(ConflictError):  # course has learners
        course_service.delete_course(course["id"])
    with pytest.raises(ConflictError):  # student is enrolled
        student_service.delete_student(student["id"])

    enrollment_service.complete_lecture(enrollment["id"], lecture["id"])
    submit(enrollment, practice)
    with pytest.raises(ConflictError):  # practice has submissions
        practice_service.delete_practice(course["id"], practice["id"])

    enrollment_service.withdraw(enrollment["id"])  # cascades to submissions
    assert db.submissions == {}
    practice_service.delete_practice(course["id"], practice["id"])
    course_service.delete_course(course["id"])
    assert db.lectures == {} and db.courses == {}


# ------------------------------------------------- enrollment & progress
def test_enrollment_rules():
    draft = new_course("Draft Course")
    student = new_student()
    with pytest.raises(ConflictError):  # course not published
        enroll(student, draft)

    course, _ = published_course()
    enroll(student, course)
    with pytest.raises(ConflictError):  # duplicate
        enroll(student, course)
    with pytest.raises(NotFoundError):
        enrollment_service.enroll({"student_id": 999, "course_id": course["id"]})
    with pytest.raises(NotFoundError):
        enrollment_service.enroll({"student_id": student["id"], "course_id": 999})


def test_lectures_must_be_completed_in_order():
    course, (first, second) = published_course(2)
    enrollment = enroll(new_student(), course)

    with pytest.raises(ConflictError, match="first"):
        enrollment_service.complete_lecture(enrollment["id"], second["id"])

    enrollment_service.complete_lecture(enrollment["id"], first["id"])
    result = enrollment_service.complete_lecture(enrollment["id"], second["id"])
    assert result["lectures_completed"] == 2
    assert result["lectures_percent"] == 100.0

    with pytest.raises(ConflictError):  # already completed
        enrollment_service.complete_lecture(enrollment["id"], second["id"])
    with pytest.raises(NotFoundError):  # not in this course
        enrollment_service.complete_lecture(enrollment["id"], 999)


# ------------------------------------------------ submissions & grading
def test_submission_requires_prerequisite_lecture_and_limits_attempts():
    course, (first, _) = published_course(2)
    practice = new_practice(course["id"], lecture_id=first["id"], max_attempts=2)
    enrollment = enroll(new_student(), course)

    with pytest.raises(ConflictError, match="before submitting"):
        submit(enrollment, practice)

    enrollment_service.complete_lecture(enrollment["id"], first["id"])
    attempt_one = submit(enrollment, practice)
    assert attempt_one["attempt"] == 1 and attempt_one["status"] == "submitted"

    with pytest.raises(ConflictError, match="waiting to be graded"):
        submit(enrollment, practice)

    grade(attempt_one, 4)
    attempt_two = submit(enrollment, practice)
    assert attempt_two["attempt"] == 2
    grade(attempt_two, 6)

    with pytest.raises(ConflictError, match="Attempt limit"):
        submit(enrollment, practice)


def test_submission_must_match_enrolled_course():
    course_a, _ = published_course(title="Course A")
    course_b, (lecture_b, _) = published_course(title="Course B")
    practice_b = new_practice(course_b["id"])
    enrollment_a = enroll(new_student(), course_a)
    with pytest.raises(BusinessRuleError):
        submit(enrollment_a, practice_b)
    with pytest.raises(NotFoundError):
        submission_service.submit(
            enrollment_a["id"], SubmissionCreate(practice_id=999, answer="x").model_dump()
        )


def test_grading_rules():
    course, _ = published_course()
    practice = new_practice(course["id"], max_points=10)
    enrollment = enroll(new_student(), course)
    submission = submit(enrollment, practice)

    with pytest.raises(BusinessRuleError):  # above max points
        grade(submission, 11)
    graded = grade(submission, 7.5)
    assert graded["status"] == "graded" and graded["score"] == 7.5 and graded["max_points"] == 10
    with pytest.raises(ConflictError):  # cannot grade twice
        grade(submission, 8)
    with pytest.raises(NotFoundError):
        submission_service.grade_submission(999, {"score": 1, "feedback": None})


# -------------------------------------------------- course completion
def test_complete_course_full_workflow():
    course, (lecture,) = published_course(1)
    practice = new_practice(course["id"], lecture_id=lecture["id"], max_points=10)
    enrollment = enroll(new_student(), course)

    progress = enrollment_service.get_progress(enrollment["id"])
    assert progress["overall_percent"] == 0.0
    assert progress["ready_to_complete"] is False
    assert len(progress["blockers"]) == 2
    with pytest.raises(ConflictError) as blocked:
        enrollment_service.complete_course(enrollment["id"])
    assert len(blocked.value.details) == 2

    enrollment_service.complete_lecture(enrollment["id"], lecture["id"])
    first = submit(enrollment, practice)
    grade(first, 5)  # 50% — below the 60% pass mark
    with pytest.raises(BusinessRuleError, match="below the passing score"):
        enrollment_service.complete_course(enrollment["id"])

    second = submit(enrollment, practice)
    grade(second, 9)  # best attempt counts: 90%
    progress = enrollment_service.get_progress(enrollment["id"])
    assert progress["ready_to_complete"] is True
    assert progress["practices"]["score_percent"] == 90.0

    done = enrollment_service.complete_course(enrollment["id"])
    assert done["status"] == "completed"
    assert done["final_score"] == 90.0 and done["final_grade"] == "A"

    with pytest.raises(ConflictError):  # already completed
        enrollment_service.complete_course(enrollment["id"])
    with pytest.raises(ConflictError):  # no more submissions
        submit(enrollment, practice)
    with pytest.raises(ConflictError):  # record is kept
        enrollment_service.withdraw(enrollment["id"])


def test_leaderboard_ranks_by_points():
    course, _ = published_course()
    practice = new_practice(course["id"], max_points=10)
    ana = enroll(new_student("Ana Adams", "ana@example.com"), course)
    ben = enroll(new_student("Ben Brown", "ben@example.com"), course)
    grade(submit(ana, practice), 4)
    grade(submit(ben, practice), 9)

    board = enrollment_service.leaderboard(course["id"], limit=10)
    assert [row["student_name"] for row in board] == ["Ben Brown", "Ana Adams"]
    assert [row["rank"] for row in board] == [1, 2]
    assert len(enrollment_service.leaderboard(course["id"], limit=1)) == 1


def test_listing_filters_and_pagination():
    seed_database()
    assert course_service.list_courses(tag="pandas")["total"] == 1
    assert course_service.list_courses(search="visualization")["total"] == 1
    assert course_service.list_courses(limit=1)["items"][0]["id"] == 1
    page = course_service.list_courses(skip=1, limit=1)
    assert page["total"] == 1 and page["items"] == []

    lectures = lecture_service.list_lectures(1, topic="missing-data")
    assert lectures["total"] == 1
    hard = practice_service.list_practices(1, difficulty="hard")
    assert hard["total"] == 1


# ------------------------------------------------------------------ seed
def test_seed_data_is_consistent():
    seed_database()
    assert len(db.courses) == 1
    assert len(db.lectures) == 13
    assert len(db.practices) == 5
    assert len(db.students) == 2
    assert all(c["status"] == "published" for c in db.courses.values())
    assert all(l["status"] == "published" for l in db.lectures.values())
    assert all(p["status"] == "published" for p in db.practices.values())

    seed_database()  # second call is a no-op
    assert len(db.courses) == 1
