"""Read-only snapshots for assertions inherited from Assignment 5 tests."""
from sqlalchemy import select
from app.database import SessionLocal, snapshot
from app import models

MODELS = {model.__tablename__: model for model in (
    models.Course, models.Lecture, models.Practice, models.Student,
    models.Enrollment, models.Submission,
)}

class StorageSnapshot:
    def __getattr__(self, table):
        with SessionLocal() as session:
            return {record.id: snapshot(record) for record in session.scalars(select(MODELS[table]))}

db = StorageSnapshot()
