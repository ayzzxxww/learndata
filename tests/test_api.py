"""HTTP-level smoke tests. Skipped automatically if FastAPI/httpx are not installed."""
import pytest

pytest.importorskip("fastapi")
pytest.importorskip("httpx")

from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402


@pytest.fixture
def client():
    return TestClient(app)  # no `with`, so the seed data is NOT loaded


def make_published_course(client, title="API Course"):
    course = client.post("/courses", json={"title": title}).json()
    lecture = client.post(
        f"/courses/{course['id']}/lectures",
        json={"title": "Lecture One", "content": "Some real lecture content here."},
    ).json()
    assert client.post(f"/courses/{course['id']}/lectures/{lecture['id']}/publish").status_code == 200
    assert client.post(f"/courses/{course['id']}/publish").status_code == 200
    return course, lecture


def test_health_and_root(client):
    assert client.get("/health").json() == {"status": "ok"}
    assert client.get("/").status_code == 200


def test_error_shapes(client):
    missing = client.get("/courses/999")
    assert missing.status_code == 404
    assert missing.json()["error"] == "not_found"

    invalid = client.post("/courses", json={"title": "x"})
    assert invalid.status_code == 422
    body = invalid.json()
    assert body["error"] == "validation_error"
    assert body["details"][0]["field"] == "body.title"

    assert client.get("/courses", params={"limit": 0}).status_code == 422
    assert client.patch("/courses/1", json={}).status_code in (404, 422)
    assert client.get("/no-such-route").status_code == 404


def test_course_crud_and_conflicts(client):
    created = client.post("/courses", json={"title": "CRUD Course", "tags": ["A", "a"]})
    assert created.status_code == 201
    course = created.json()
    assert course["status"] == "draft" and course["tags"] == ["a"]

    assert client.post("/courses", json={"title": "crud course"}).status_code == 409
    patched = client.patch(f"/courses/{course['id']}", json={"level": "advanced"})
    assert patched.status_code == 200 and patched.json()["level"] == "advanced"
    assert client.post(f"/courses/{course['id']}/publish").status_code == 422  # no lectures yet
    assert client.delete(f"/courses/{course['id']}").status_code == 204
    assert client.get(f"/courses/{course['id']}").status_code == 404


def test_full_learning_workflow(client):
    course, lecture = make_published_course(client)
    cid, lid = course["id"], lecture["id"]

    practice = client.post(
        f"/courses/{cid}/practices",
        json={"title": "Practice One", "tasks": ["Do it"], "max_points": 10, "lecture_id": lid},
    ).json()
    assert client.post(f"/courses/{cid}/practices/{practice['id']}/publish").status_code == 200

    student = client.post("/students", json={"name": "Test Student", "email": "T@Example.com"}).json()
    assert student["email"] == "t@example.com"
    assert client.post("/students", json={"name": "Other", "email": "t@example.com"}).status_code == 409

    enrollment = client.post("/enrollments", json={"student_id": student["id"], "course_id": cid})
    assert enrollment.status_code == 201
    eid = enrollment.json()["id"]
    assert client.post("/enrollments", json={"student_id": student["id"], "course_id": cid}).status_code == 409

    sub_url = f"/enrollments/{eid}/submissions"
    answer = {"practice_id": practice["id"], "answer": "done"}
    assert client.post(sub_url, json=answer).status_code == 409  # lecture not completed yet

    assert client.post(f"/enrollments/{eid}/lectures/{lid}/complete").status_code == 200
    submission = client.post(sub_url, json=answer)
    assert submission.status_code == 201
    sid = submission.json()["id"]

    assert client.patch(f"/submissions/{sid}/grade", json={"score": 99}).status_code == 422
    graded = client.patch(f"/submissions/{sid}/grade", json={"score": 8, "feedback": "Nice"})
    assert graded.status_code == 200 and graded.json()["status"] == "graded"
    assert client.patch(f"/submissions/{sid}/grade", json={"score": 8}).status_code == 409

    progress = client.get(f"/enrollments/{eid}/progress").json()
    assert progress["ready_to_complete"] is True

    done = client.post(f"/enrollments/{eid}/complete")
    assert done.status_code == 200
    assert done.json()["final_grade"] == "B"

    board = client.get(f"/courses/{cid}/leaderboard").json()
    assert board[0]["student_name"] == "Test Student"
    assert client.delete(f"/enrollments/{eid}").status_code == 409
