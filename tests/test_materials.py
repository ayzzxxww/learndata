from pathlib import Path

from fastapi.testclient import TestClient

from app.dependencies import get_current_user
from app.main import app
from app.seed import seed_database


def test_frontend_and_authenticated_materials():
    seed_database()
    with TestClient(app) as client:
        assert client.get("/learn/").status_code == 200
        assert client.get("/learn/app.js").status_code == 200
        course = client.get("/courses").json()["items"][0]
        courses = f"/courses/{course['id']}"
        lectures = client.get(f"{courses}/lectures").json()["items"]
        lecture = next(item for item in lectures if item["files"])
        url = f"{courses}/lectures/{lecture['id']}/files"
        response = client.get(f"{url}/0")
        assert response.status_code == 200
        assert response.content == Path(lecture["files"][0]).read_bytes()
        assert client.get(f"{url}/-1").status_code == 404
        practice = client.get(f"{courses}/practices").json()["items"][0]
        response = client.get(f"{courses}/practices/{practice['id']}/dataset")
        assert response.status_code == 200
        assert response.content == Path(practice["dataset"]).read_bytes()
        admin_override = app.dependency_overrides.pop(get_current_user)
        try:
            assert client.get(f"{url}/0").status_code == 401
        finally:
            app.dependency_overrides[get_current_user] = admin_override
