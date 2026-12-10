import os
from datetime import datetime, timedelta, timezone
import jwt
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from app.main import app
from app.database import SessionLocal
from app.models import User, Student
from app.core.security import secret_key, ISSUER, AUDIENCE
from app.services.auth_service import promote_admin
from tests.test_services import published_course, new_practice

@pytest.fixture
def client():
    with TestClient(app) as c:
        yield c

def account(c, email='alice@example.com'):
    payload = {'name':'Test Student', 'email':email, 'password':'Correct-password-123'}
    r = c.post('/auth/register', json=payload)
    assert r.status_code == 201, r.text
    user = r.json()
    login = c.post('/auth/login', json={k:payload[k] for k in ('email','password')})
    assert login.status_code == 200
    return user, {'Authorization':'Bearer '+login.json()['access_token']}

def test_registration_hash_duplicate_validation(client):
    user, headers = account(client)
    assert user['role'] == 'student' and 'password_hash' not in user
    with SessionLocal() as db:
        record = db.get(User, user['id'])
        assert record.password_hash.startswith('$argon2id$')
        assert record.password_hash != 'Correct-password-123'
        assert db.get(Student, record.student_id) is not None
    assert client.get('/auth/me', headers=headers).json() == user
    duplicate = client.post('/auth/register', json={'name':'Other', 'email':'ALICE@example.com','password':'Another-password'})
    assert duplicate.status_code == 409
    for extra in [{'role':'admin'}, {'student_id':1}, {'is_active':1}, {'password':'short'}]:
        payload = {'name':'New Student','email':'new@example.com','password':'Correct-password-123'} | extra
        assert client.post('/auth/register', json=payload).status_code == 422
    with SessionLocal() as db:
        assert len(list(db.scalars(select(User)))) == 1

def test_invalid_credentials_and_missing_token(client):
    account(client)
    for email, password in [('alice@example.com','wrong'),('unknown@example.com','wrong')]:
        r=client.post('/auth/login',json={'email':email,'password':password})
        assert r.status_code == 401 and r.headers['www-authenticate'] == 'Bearer'
    for path in ['/auth/me','/courses','/students','/enrollments','/submissions']:
        r=client.get(path)
        assert r.status_code == 401 and r.headers['www-authenticate'] == 'Bearer'
    assert client.get('/health').status_code == 200

@pytest.mark.parametrize('kind', ['malformed','expired','wrong_signature','missing_exp','wrong_audience','unknown_user','wrong_algorithm'])
def test_bad_tokens(client, kind):
    user,_=account(client)
    now=datetime.now(timezone.utc)
    claims={'sub':str(user['id']), 'iat':now, 'exp':now+timedelta(minutes=5),'iss':ISSUER,'aud':AUDIENCE}
    key=secret_key()
    algorithm='HS256'
    if kind=='expired': claims['exp']=now-timedelta(seconds=5)
    if kind=='missing_exp': del claims['exp']
    if kind=='wrong_audience': claims['aud']='other'
    if kind=='unknown_user': claims['sub']='99999'
    if kind=='wrong_signature': key='different-secret-with-at-least-32-bytes'
    if kind=='wrong_algorithm': algorithm='HS384'
    token='broken.token' if kind=='malformed' else jwt.encode(claims,key,algorithm=algorithm)
    assert client.get('/auth/me',headers={'Authorization':'Bearer '+token}).status_code==401

def test_admin_roles_are_read_from_database(client):
    user,h=account(client)
    assert client.post('/courses',json={'title':'Admin course'},headers=h).status_code==403
    promote_admin(user['email'])
    # Existing token sees the current DB role, no trusted role claim in the JWT.
    assert client.post('/courses',json={'title':'Admin course'},headers=h).status_code==201
    with SessionLocal.begin() as db:
        db.get(User,user['id']).role='student'
    assert client.post('/courses',json={'title':'Another course'},headers=h).status_code==403
    with SessionLocal.begin() as db:
        db.get(User,user['id']).is_active=0
    assert client.get('/auth/me',headers=h).status_code==401
    assert client.post('/auth/login',json={'email':user['email'],'password':'Correct-password-123'}).status_code==401

def test_ownership_and_full_authenticated_workflow(client):
    a,ha=account(client)
    b,hb=account(client,'bob@example.com')
    admin,had=account(client,'admin@example.com');promote_admin(admin['email'])
    course,(lecture,)=published_course(1)
    practice=new_practice(course['id'],lecture_id=lecture['id'])
    body={'student_id':a['student_id'],'course_id':course['id']}
    assert client.post('/enrollments',json=body,headers=hb).status_code==403
    r=client.post('/enrollments',json=body,headers=ha);assert r.status_code==201
    eid=r.json()['id'];base=f'/enrollments/{eid}'
    for method,path in [('get',base),('delete',base),('get',base+'/progress'),('post',base+'/complete'),('post',base+f"/lectures/{lecture['id']}/complete"),('get',base+'/submissions')]:
        assert getattr(client,method)(path,headers=hb).status_code==403
    assert client.get('/enrollments',params={'student_id':a['student_id']},headers=hb).json()['total']==0
    assert client.post(base+f"/lectures/{lecture['id']}/complete",headers=ha).status_code==200
    submission={'practice_id':practice['id'],'answer':'Completed work'}
    assert client.post(base+'/submissions',json=submission,headers=hb).status_code==403
    r=client.post(base+'/submissions',json=submission,headers=ha);assert r.status_code==201
    sid=r.json()['id']
    assert client.get(f'/submissions/{sid}',headers=hb).status_code==403
    assert client.get('/submissions',params={'student_id':a['student_id']},headers=hb).json()['total']==0
    assert client.get('/submissions',headers=ha).json()['total']==1
    grade=f'/submissions/{sid}/grade'
    assert client.patch(grade,json={'score':8},headers=ha).status_code==403
    assert client.patch(grade,json={'score':8},headers=had).status_code==200
    assert client.post(base+'/complete',headers=ha).json()['final_grade']=='B'
    assert client.get('/students',headers=ha).status_code==403
    assert client.patch(f"/students/{b['student_id']}",json={'name':'Hacked'},headers=ha).status_code==403
    assert client.delete(f"/students/{b['student_id']}",headers=ha).status_code==403
    assert client.get('/students',headers=had).status_code==200
    for path in [f"/courses/{course['id']}",f"/courses/{course['id']}/lectures/{lecture['id']}",f"/courses/{course['id']}/practices/{practice['id']}"]:
        assert client.patch(path,json={'title':'Changed'},headers=ha).status_code==403
        assert client.delete(path,headers=ha).status_code==403

def test_secret_required(monkeypatch):
    monkeypatch.delenv('JWT_SECRET_KEY',raising=False)
    with pytest.raises(RuntimeError,match='JWT_SECRET_KEY'):
        secret_key()

def test_user_and_token_survive_new_process(client):
    import subprocess
    import sys
    from pathlib import Path
    user,headers=account(client)
    code = "from app.services.auth_service import authenticate; u=authenticate('alice@example.com','Correct-password-123'); assert u is not None; print(u['id'])"
    result=subprocess.run([sys.executable,'-c',code],cwd=Path(__file__).resolve().parents[1],capture_output=True,text=True,check=True)
    assert int(result.stdout.strip())==user['id']
    assert client.get('/auth/me',headers=headers).status_code==200


def test_all_business_routes_require_token(client):
    # Check every registered business operation, including future additions.
    for route in app.routes:
        path=getattr(route,'path','')
        if not path.startswith(('/courses','/students','/enrollments','/submissions')):
            continue
        import re
        url=re.sub(r'\{[^}]+\}', '1',path)
        for method in route.methods:
            response=client.request(method,url,json={})
            assert response.status_code==401, (method,url,response.text)
