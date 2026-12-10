"""Reusable JWT authentication and resource access dependencies."""
import jwt
from starlette.concurrency import run_in_threadpool
from fastapi import Depends, HTTPException, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.core.security import decode_token
from app.services.auth_service import find_active_user
from app.services import enrollment_service, submission_service

bearer = HTTPBearer(auto_error=False)

def unauthorized():
    return HTTPException(401, "Invalid or missing access token", headers={"WWW-Authenticate": "Bearer"})

def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(bearer)):
    if credentials is None:
        raise unauthorized()
    try:
        user_id = decode_token(credentials.credentials)
    except jwt.InvalidTokenError:
        raise unauthorized()
    user = find_active_user(user_id)
    if user is None:
        raise unauthorized()
    return user

def require_admin(user=Depends(get_current_user)):
    if user["role"] != "admin":
        raise HTTPException(403, "Administrator permission required")
    return user

async def authorize_resource(request: Request, user=Depends(get_current_user)):
    """Fail closed for all student/profile/enrollment/submission routes.

    Ownership IDs cannot be edited by the API. Role is loaded from DB on every request.
    Collection endpoints additionally scope their SQL/service filters in the router.
    """
    if user["role"] == "admin":
        return
    path = request.url.path
    if path.startswith("/students"):
        raise HTTPException(403, "Student management is administrator-only; use /auth/me")
    if path.endswith("/grade"):
        raise HTTPException(403, "Only administrators may grade submissions")
    eid = request.path_params.get("enrollment_id")
    sid = request.path_params.get("submission_id")
    if eid is not None:
        try:
            record_id = int(eid)
        except ValueError:
            raise HTTPException(422, "enrollment_id must be an integer")
        record = await run_in_threadpool(enrollment_service.get_enrollment, record_id)
        if record["student_id"] != user["student_id"]:
            raise HTTPException(403, "This enrollment belongs to another student")
    if sid is not None:
        try:
            record_id = int(sid)
        except ValueError:
            raise HTTPException(422, "submission_id must be an integer")
        record = await run_in_threadpool(submission_service.get_submission, record_id)
        if record["student_id"] != user["student_id"]:
            raise HTTPException(403, "This submission belongs to another student")
    if path.rstrip("/") == "/enrollments" and request.method == "POST":
        # Invalid bodies are left to Pydantic, which returns 422.
        try:
            body = await request.json()
        except ValueError:
            return
        if isinstance(body, dict) and str(body.get("student_id")) != str(user["student_id"]):
            raise HTTPException(403, "You may enroll only your own student profile")
