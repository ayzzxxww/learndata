import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from app.database import engine
from starlette.concurrency import run_in_threadpool

from app.core.handlers import register_exception_handlers
from app.routers import courses, enrollments, lectures, practices, students, submissions
from app.seed import seed_database
from app.routers import auth, materials, gamification
from app.core.security import secret_key, token_minutes
from app.schemas.common import error_responses

TAGS_METADATA = [
    {"name": "Courses", "description": "Course catalogue and lifecycle (draft → published → archived)."},
    {"name": "Lectures", "description": "Lecture materials that belong to a course."},
    {"name": "Practices", "description": "Hands-on assignments, optionally tied to a lecture."},
    {"name": "Students", "description": "Learners."},
    {"name": "Enrollments & Progress", "description": "Enrolling, completing lectures, progress and course completion."},
    {"name": "Practice Submissions", "description": "Submitting and grading practice work."},
    {"name": "Meta", "description": "Service information."},
]


@asynccontextmanager
async def lifespan(app: FastAPI):
    secret_key()
    token_minutes()
    if os.getenv("LEARNDATA_SEED", "1") != "0":
        await run_in_threadpool(seed_database)
    yield


app = FastAPI(
    title="LearnData API",
    version="3.0.0",
    description=(
        "Learning platform backend with lecture materials and practices for "
        "**Data Wrangling** and **Data Visualization**.\n\n"
        "Main workflows: (1) course publishing, (2) enrollment and lecture progress, "
        "(3) practice submission and grading, ending in course completion. "
        "Data is persisted in PostgreSQL using SQLAlchemy and Alembic."
    ),
    openapi_tags=TAGS_METADATA,
    lifespan=lifespan,
    responses=error_responses(422),
)

register_exception_handlers(app)
app.include_router(auth.router)

app.include_router(courses.router)
app.include_router(lectures.router)
app.include_router(practices.router)
app.include_router(students.router)
app.include_router(enrollments.router)
app.include_router(submissions.router)
app.include_router(materials.router)
app.include_router(gamification.router)


@app.get("/", tags=["Meta"], summary="API information")
async def root():
    return {"name": "LearnData API", "version": app.version, "docs": "/docs"}


@app.get("/health", tags=["Meta"], summary="Health check")
def health():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        return {"status": "ok"}
    except SQLAlchemyError:
        return JSONResponse(status_code=503, content={"error": "database_unavailable", "message": "Database is unavailable", "details": None})


@app.get("/learn", include_in_schema=False)
def frontend_redirect():
    return RedirectResponse("/learn/")


app.mount(
    "/learn",
    StaticFiles(directory=Path(__file__).resolve().parents[1] / "frontend", html=True),
    name="frontend",
)
