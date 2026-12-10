"""SQLAlchemy domain models. Mapping helpers preserve Assignment 5 service rules."""
from sqlalchemy import (Column, Integer, String, Text, Float, DateTime, Date, JSON,
                        ForeignKey, ForeignKeyConstraint, UniqueConstraint, CheckConstraint, Index, func)
from sqlalchemy.orm import DeclarativeBase, relationship, attribute_keyed_dict
from sqlalchemy.ext.associationproxy import association_proxy


class Base(DeclarativeBase):
    def keys(self):
        return [c.key for c in self.__table__.columns]

    def __getitem__(self, key):
        return getattr(self, key)

    def __setitem__(self, key, value):
        setattr(self, key, value)

    def update(self, changes):
        for key, value in changes.items():
            setattr(self, key, value)


class Timestamps:
    created_at = Column(DateTime(timezone=True), nullable=False)
    updated_at = Column(DateTime(timezone=True), nullable=False)


class Course(Timestamps, Base):
    __tablename__ = "courses"
    id = Column(Integer, primary_key=True)
    title = Column(String(100), nullable=False)
    description = Column(String(1000), nullable=False)
    level = Column(String(20), nullable=False)
    tags = Column(JSON, nullable=False)
    status = Column(String(20), nullable=False)
    lectures = relationship("Lecture", back_populates="course", passive_deletes="all")
    practices = relationship("Practice", back_populates="course", passive_deletes="all")
    enrollments = relationship("Enrollment", back_populates="course", passive_deletes="all")
    __table_args__ = (
        Index("uq_courses_title_lower", func.lower(title), unique=True),
        CheckConstraint("status IN ('draft','published','archived')", name="ck_course_status"),
        CheckConstraint("level IN ('beginner','intermediate','advanced')", name="ck_course_level"),
    )


class Lecture(Timestamps, Base):
    __tablename__ = "lectures"
    id = Column(Integer, primary_key=True)
    course_id = Column(Integer, ForeignKey("courses.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(120), nullable=False)
    content = Column(Text, nullable=False)
    topics = Column(JSON, nullable=False)
    files = Column(JSON, nullable=False)
    order = Column(Integer, nullable=False)
    duration_minutes = Column(Integer, nullable=False)
    status = Column(String(20), nullable=False)
    course = relationship("Course", back_populates="lectures")
    __table_args__ = (
        UniqueConstraint("course_id", "order", name="uq_lecture_order"),
        UniqueConstraint("id", "course_id", name="uq_lecture_course"),
        CheckConstraint('"order" BETWEEN 1 AND 1000', name="ck_lecture_order"),
        CheckConstraint("duration_minutes BETWEEN 1 AND 480", name="ck_lecture_duration"),
        CheckConstraint("status IN ('draft','published','archived')", name="ck_lecture_status"),
    )


class Practice(Timestamps, Base):
    __tablename__ = "practices"
    id = Column(Integer, primary_key=True)
    course_id = Column(Integer, ForeignKey("courses.id", ondelete="CASCADE"), nullable=False, index=True)
    lecture_id = Column(Integer, nullable=True)
    title = Column(String(120), nullable=False)
    description = Column(String(2000), nullable=False)
    difficulty = Column(String(10), nullable=False)
    max_points = Column(Integer, nullable=False)
    max_attempts = Column(Integer, nullable=False)
    tasks = Column(JSON, nullable=False)
    dataset = Column(String(200))
    status = Column(String(20), nullable=False)
    course = relationship("Course", back_populates="practices", overlaps="lecture")
    lecture = relationship("Lecture", foreign_keys=[lecture_id, course_id], overlaps="course,practices")
    submissions = relationship("Submission", back_populates="practice", passive_deletes="all", overlaps="enrollment,submissions")
    __table_args__ = (
        ForeignKeyConstraint(["lecture_id", "course_id"], ["lectures.id", "lectures.course_id"], name="fk_practice_lecture_course", ondelete="RESTRICT"),
        UniqueConstraint("id", "course_id", name="uq_practice_course"),
        Index("uq_practice_title_lower", course_id, func.lower(title), unique=True),
        CheckConstraint("max_points BETWEEN 1 AND 100", name="ck_practice_points"),
        CheckConstraint("max_attempts BETWEEN 1 AND 10", name="ck_practice_attempts"),
        CheckConstraint("difficulty IN ('easy','medium','hard')", name="ck_practice_difficulty"),
        CheckConstraint("status IN ('draft','published','archived')", name="ck_practice_status"),
    )


class Student(Base):
    __tablename__ = "students"
    id = Column(Integer, primary_key=True)
    name = Column(String(60), nullable=False)
    email = Column(String(120), nullable=False)
    created_at = Column(DateTime(timezone=True), nullable=False)
    enrollments = relationship("Enrollment", back_populates="student", passive_deletes="all")
    __table_args__ = (Index("uq_student_email_lower", func.lower(email), unique=True),)


class Enrollment(Base):
    __tablename__ = "enrollments"
    id = Column(Integer, primary_key=True)
    student_id = Column(Integer, ForeignKey("students.id", ondelete="RESTRICT"), nullable=False, index=True)
    course_id = Column(Integer, ForeignKey("courses.id", ondelete="RESTRICT"), nullable=False, index=True)
    status = Column(String(20), nullable=False)
    enrolled_at = Column(DateTime(timezone=True), nullable=False)
    completed_at = Column(DateTime(timezone=True))
    final_score = Column(Float)
    final_grade = Column(String(1))
    student = relationship("Student", back_populates="enrollments")
    course = relationship("Course", back_populates="enrollments")
    submissions = relationship("Submission", back_populates="enrollment", passive_deletes="all", overlaps="practice,submissions")
    completions = relationship("LectureCompletion", collection_class=attribute_keyed_dict("lecture_id"), cascade="all, delete-orphan", passive_deletes=True)
    completed_lectures = association_proxy("completions", "completed_at")

    def keys(self):
        return super().keys() + ["completed_lectures"]

    __table_args__ = (
        UniqueConstraint("student_id", "course_id", name="uq_student_course"),
        UniqueConstraint("id", "student_id", "course_id", name="uq_enrollment_owner_course"),
        UniqueConstraint("id", "course_id", name="uq_enrollment_course"),
        CheckConstraint("status IN ('active','completed')", name="ck_enrollment_status"),
        CheckConstraint("final_score IS NULL OR final_score BETWEEN 0 AND 100", name="ck_final_score"),
        CheckConstraint("(status = 'active' AND completed_at IS NULL AND final_score IS NULL AND final_grade IS NULL) OR (status = 'completed' AND completed_at IS NOT NULL AND final_score IS NOT NULL AND final_grade IS NOT NULL AND final_score >= 60 AND final_grade IN ('A','B','C','D'))", name="ck_completion_result"),
    )


class LectureCompletion(Base):
    __tablename__ = "lecture_completions"
    enrollment_id = Column(Integer, primary_key=True)
    lecture_id = Column(Integer, primary_key=True)
    course_id = Column(Integer, nullable=False)
    completed_at = Column(DateTime(timezone=True), nullable=False)
    __table_args__ = (
        ForeignKeyConstraint(["enrollment_id", "course_id"], ["enrollments.id", "enrollments.course_id"], name="fk_completion_enrollment", ondelete="CASCADE"),
        ForeignKeyConstraint(["lecture_id", "course_id"], ["lectures.id", "lectures.course_id"], name="fk_completion_lecture", ondelete="RESTRICT"),
    )


class Submission(Base):
    __tablename__ = "submissions"
    id = Column(Integer, primary_key=True)
    enrollment_id = Column(Integer, nullable=False, index=True)
    student_id = Column(Integer, nullable=False, index=True)
    course_id = Column(Integer, nullable=False)
    practice_id = Column(Integer, nullable=False, index=True)
    attempt = Column(Integer, nullable=False)
    answer = Column(Text, nullable=False)
    notebook_url = Column(String(500))
    status = Column(String(20), nullable=False)
    score = Column(Float)
    feedback = Column(String(1000))
    submitted_at = Column(DateTime(timezone=True), nullable=False)
    graded_at = Column(DateTime(timezone=True))
    enrollment = relationship("Enrollment", back_populates="submissions", overlaps="practice,submissions")
    practice = relationship("Practice", back_populates="submissions", overlaps="enrollment,submissions")
    __table_args__ = (
        ForeignKeyConstraint(["enrollment_id", "student_id", "course_id"], ["enrollments.id", "enrollments.student_id", "enrollments.course_id"], name="fk_submission_enrollment", ondelete="CASCADE"),
        ForeignKeyConstraint(["practice_id", "course_id"], ["practices.id", "practices.course_id"], name="fk_submission_practice", ondelete="RESTRICT"),
        UniqueConstraint("enrollment_id", "practice_id", "attempt", name="uq_submission_attempt"),
        CheckConstraint("attempt BETWEEN 1 AND 10", name="ck_submission_attempt"),
        CheckConstraint("(status = 'submitted' AND score IS NULL AND graded_at IS NULL) OR (status = 'graded' AND score IS NOT NULL AND score >= 0 AND score <= 100 AND graded_at IS NOT NULL)", name="ck_submission_grade"),
    )

Index("uq_pending_submission", Submission.enrollment_id, Submission.practice_id, unique=True,
      postgresql_where=Submission.status == "submitted", sqlite_where=Submission.status == "submitted")


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    email = Column(String(120), nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(20), nullable=False, default="student")
    is_active = Column(Integer, nullable=False, default=1)
    student_id = Column(Integer, ForeignKey("students.id", ondelete="RESTRICT"), nullable=False, unique=True)
    created_at = Column(DateTime(timezone=True), nullable=False)
    student = relationship("Student")
    __table_args__ = (
        Index("uq_users_email_lower", func.lower(email), unique=True),
        CheckConstraint("role IN ('student', 'admin')", name="ck_user_role"),
        CheckConstraint("is_active IN (0, 1)", name="ck_user_active"),
    )


class GamificationProfile(Base):
    __tablename__ = "gamification_profiles"
    student_id = Column(Integer, ForeignKey("students.id", ondelete="CASCADE"), primary_key=True)
    total_xp = Column(Integer, nullable=False, default=0)
    current_streak = Column(Integer, nullable=False, default=0)
    longest_streak = Column(Integer, nullable=False, default=0)
    last_active_date = Column(Date)


class GamificationEvent(Base):
    __tablename__ = "gamification_events"
    id = Column(Integer, primary_key=True)
    student_id = Column(Integer, ForeignKey("students.id", ondelete="CASCADE"), nullable=False, index=True)
    event_key = Column(String(160), nullable=False)
    kind = Column(String(30), nullable=False)
    xp = Column(Integer, nullable=False)
    created_at = Column(DateTime(timezone=True), nullable=False)
    __table_args__ = (UniqueConstraint("student_id", "event_key", name="uq_gamification_event_key"),)


class PythonDraft(Base):
    __tablename__ = "python_drafts"
    student_id = Column(Integer, ForeignKey("students.id", ondelete="CASCADE"), primary_key=True)
    lesson_key = Column(String(100), primary_key=True)
    code = Column(Text, nullable=False)
    updated_at = Column(DateTime(timezone=True), nullable=False)
