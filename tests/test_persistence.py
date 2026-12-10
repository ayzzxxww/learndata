"""Assignment 6: persistence, transactions, database constraints, migrations."""
import os
from pathlib import Path
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import pytest
from sqlalchemy import insert, select, func, update
from sqlalchemy.exc import IntegrityError
from fastapi.testclient import TestClient
from app.database import engine, SessionLocal, transactional
from app.main import app
from app.models import Course, Enrollment, LectureCompletion, Practice, Student, Submission
from app.services import course_service, student_service, enrollment_service
from app.seed import seed_database
from tests.test_services import published_course, new_student, enroll, new_practice, submit

ROOT = Path(__file__).resolve().parents[1]


def test_survives_new_process(tmp_path):
    env = dict(os.environ, DATABASE_URL=f"sqlite:///{tmp_path / 'restart.db'}", LEARNDATA_SEED="0")
    def run(*args):
        return subprocess.run([sys.executable, *args], cwd=ROOT, env=env, check=True, capture_output=True, text=True).stdout
    run('-m', 'alembic', 'upgrade', 'head')
    run('-c', "from app.services.student_service import create_student; create_student({'name':'Persistent Student','email':'persist@example.com'})")
    result = run('-c', "from app.services.student_service import list_students; print(list_students()['items'][0]['email'])")
    assert result.strip() == 'persist@example.com'


def test_migration_round_trip(tmp_path):
    env = dict(os.environ, DATABASE_URL=f"sqlite:///{tmp_path / 'migrations.db'}")
    for revision in ('head', 'base', 'head'):
        direction = 'downgrade' if revision == 'base' else 'upgrade'
        subprocess.run([sys.executable, '-m', 'alembic', direction, revision], cwd=ROOT, env=env, check=True, capture_output=True)
    subprocess.run([sys.executable, '-m', 'alembic', 'check'], cwd=ROOT, env=env, check=True, capture_output=True)


def test_failed_transaction_rolls_back_all_changes():
    @transactional
    def failing_operation():
        student_service.create_student({'name': 'Rollback Student', 'email': 'rollback@example.com'})
        raise RuntimeError('simulated later failure')
    with pytest.raises(RuntimeError):
        failing_operation()
    assert student_service.list_students()['total'] == 0
    # Session was closed/reset: the next independent request works.
    assert new_student()['id'] > 0


def test_seed_is_atomic(monkeypatch):
    import app.seed as seed
    def fail(*args, **kwargs):
        raise RuntimeError('simulated invalid seed')
    monkeypatch.setattr(seed.practice_service, 'create_practice', fail)
    with pytest.raises(RuntimeError):
        seed.seed_database()
    assert course_service.list_courses()['total'] == 0


def test_database_rejects_duplicates_and_missing_foreign_keys():
    course, _ = published_course(1)
    student = new_student()
    enrollment = enroll(student, course)
    with pytest.raises(IntegrityError), engine.begin() as conn:
        conn.execute(insert(Enrollment).values(student_id=student['id'], course_id=course['id'], status='active', enrolled_at=enrollment['enrolled_at']))
    with pytest.raises(IntegrityError), engine.begin() as conn:
        conn.execute(insert(Enrollment).values(student_id=99999, course_id=course['id'], status='active', enrolled_at=enrollment['enrolled_at']))
    with pytest.raises(IntegrityError), engine.begin() as conn:
        conn.execute(insert(Student).values(name='Duplicate', email=student['email'].upper(), created_at=student['created_at']))


def test_database_rejects_cross_course_links():
    a, (lecture_a,) = published_course(1, title='Course A')
    b, (lecture_b,) = published_course(1, title='Course B')
    enrollment = enroll(new_student(), a)
    practice = new_practice(a['id'])
    submission = submit(enrollment, practice)
    with pytest.raises(IntegrityError), engine.begin() as conn:
        conn.execute(update(Practice).where(Practice.id == practice['id']).values(lecture_id=lecture_b['id']))
    with pytest.raises(IntegrityError), engine.begin() as conn:
        conn.execute(insert(LectureCompletion).values(enrollment_id=enrollment['id'], lecture_id=lecture_b['id'], course_id=a['id'], completed_at=enrollment['enrolled_at']))
    with pytest.raises(IntegrityError), engine.begin() as conn:
        conn.execute(update(Submission).where(Submission.id == submission['id']).values(course_id=b['id']))


def test_database_rejects_invalid_grade_and_double_pending():
    course, _ = published_course(1)
    enrollment = enroll(new_student(), course)
    practice = new_practice(course['id'])
    submission = submit(enrollment, practice)
    with pytest.raises(IntegrityError), engine.begin() as conn:
        conn.execute(update(Submission).where(Submission.id == submission['id']).values(status='graded', score=None, graded_at=submission['submitted_at']))
    with pytest.raises(IntegrityError), engine.begin() as conn:
        conn.execute(insert(Submission).values(enrollment_id=enrollment['id'], student_id=enrollment['student_id'], course_id=course['id'], practice_id=practice['id'], attempt=2, answer='duplicate pending', status='submitted', submitted_at=submission['submitted_at']))


def test_delete_course_removes_linked_content_in_safe_order():
    course, (lecture,) = published_course(1)
    new_practice(course['id'], lecture_id=lecture['id'])
    course_service.delete_course(course['id'])
    assert course_service.list_courses()['total'] == 0


def test_progress_survives_session_and_engine_restart():
    course, (lecture,) = published_course(1)
    enrollment = enroll(new_student(), course)
    enrollment_service.complete_lecture(enrollment['id'], lecture['id'])
    engine.dispose()
    assert enrollment_service.get_enrollment(enrollment['id'])['completed_lecture_ids'] == [lecture['id']]
    enrollment_service.withdraw(enrollment['id'])
    with SessionLocal() as session:
        assert session.scalar(select(func.count()).select_from(LectureCompletion)) == 0


def test_startup_twice_preserves_user_changes(monkeypatch):
    monkeypatch.setenv('LEARNDATA_SEED', '1')
    with TestClient(app) as client:
        course = client.get('/courses').json()['items'][0]
        assert client.patch(f"/courses/{course['id']}", json={'description':'User edit survives restart'}).status_code == 200
    engine.dispose()
    with TestClient(app) as client:
        courses = client.get('/courses').json()
        assert courses['total'] == 1
        assert courses['items'][0]['description'] == 'User edit survives restart'


@pytest.mark.skipif(engine.dialect.name != 'postgresql', reason='requires TEST_DATABASE_URL pointing to disposable PostgreSQL')
def test_concurrent_submission_is_serialized():
    course, _ = published_course(1)
    enrollment = enroll(new_student(), course)
    practice = new_practice(course['id'])
    def send(_):
        with TestClient(app) as client:
            return client.post(f"/enrollments/{enrollment['id']}/submissions", json={'practice_id':practice['id'], 'answer':'answer'}).status_code
    with ThreadPoolExecutor(max_workers=2) as pool:
        assert sorted(pool.map(send, range(2))) == [201, 409]
