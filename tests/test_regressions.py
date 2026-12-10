from pathlib import Path

from fastapi.testclient import TestClient

from app.main import app
from tests.storage_snapshot import db
from app.seed import seed_database


def test_default_startup_and_material_references(monkeypatch):
    monkeypatch.delenv('LEARNDATA_SEED', raising=False)
    with TestClient(app) as client:
        assert client.get('/health').status_code == 200
        assert client.get('/docs').status_code == 200
        assert client.get('/openapi.json').status_code == 200
        lectures = client.get('/courses/1/lectures').json()['items']
        assert len(lectures) == 13
        assert any(l['files'] for l in lectures)
        root = Path(__file__).resolve().parents[1]
        for lecture in lectures:
            for file in lecture['files']:
                assert (root / file).is_file(), file
        for practice in db.practices.values():
            assert (root / practice['dataset']).is_file()


def test_published_practice_cannot_link_to_draft_or_archived_lecture():
    seed_database()
    with TestClient(app) as client:
        practice = next(iter(db.practices.values()))
        old_link = practice['lecture_id']
        lecture = client.post('/courses/1/lectures', json={
            'title': 'New Lecture', 'content': 'Enough content for a published lecture.'
        }).json()
        url = f"/courses/1/practices/{practice['id']}"
        assert client.patch(url, json={'lecture_id': lecture['id']}).status_code == 422
        assert db.practices[practice['id']]['lecture_id'] == old_link
        client.post(f"/courses/1/lectures/{lecture['id']}/publish")
        client.post(f"/courses/1/lectures/{lecture['id']}/archive")
        assert client.patch(url, json={'lecture_id': lecture['id']}).status_code == 422
        assert db.practices[practice['id']]['lecture_id'] == old_link
        assert client.patch(url, json={'lecture_id': None}).status_code == 200


def test_lecture_files_crud():
    seed_database()
    with TestClient(app) as client:
        r = client.post('/courses/1/lectures', json={
            'title': 'File Example', 'files': ['materials/example.pdf']
        })
        assert r.status_code == 201
        lid = r.json()['id']
        assert r.json()['files'] == ['materials/example.pdf']
        r = client.patch(f'/courses/1/lectures/{lid}', json={'files': []})
        assert r.status_code == 200 and r.json()['files'] == []
        assert client.patch(f'/courses/1/lectures/{lid}', json={'files': None}).status_code == 422
