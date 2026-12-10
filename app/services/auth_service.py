from sqlalchemy import select, func
from datetime import timezone
from app.database import transactional, session
from app.models import User, Student
from app.core.exceptions import ConflictError
from app.core.utils import utcnow
from app.core.security import password_hasher, DUMMY_HASH
from app.services.student_service import create_student


def public_user(user):
    result = {key: getattr(user, key) for key in ("id", "email", "role", "student_id", "created_at")}
    if result["created_at"].tzinfo is None:
        result["created_at"] = result["created_at"].replace(tzinfo=timezone.utc)
    return result

@transactional
def register(data):
    email = data.email.lower()
    if session().scalar(select(User.id).where(func.lower(User.email) == email)):
        raise ConflictError("Email is already registered")
    # Seeded classroom roster entries can claim their own record at sign-up.
    student = session().scalar(select(Student).where(func.lower(Student.email) == email))
    if student is None:
        created = create_student({"name": data.name, "email": email})
        student = session().get(Student, created["id"])
    else:
        student.name = data.name
    user = User(email=email, password_hash=password_hasher.hash(data.password.get_secret_value()),
                role="student", is_active=1, student_id=student.id, created_at=utcnow())
    session().add(user)
    session().flush()
    return public_user(user)

@transactional
def authenticate(email, password):
    user = session().scalar(select(User).where(func.lower(User.email) == email.lower()))
    valid = password_hasher.verify(password, user.password_hash if user else DUMMY_HASH)
    if user is None or not valid or not user.is_active:
        return None
    return public_user(user)

@transactional
def find_active_user(user_id):
    user = session().get(User, user_id)
    return public_user(user) if user is not None and user.is_active else None

@transactional
def promote_admin(email):
    user = session().scalar(select(User).where(func.lower(User.email) == email.lower()))
    if user is None:
        raise ValueError("Register this user first through /auth/register")
    user.role = "admin"
    return public_user(user)
