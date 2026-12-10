"""SQLAlchemy CRUD only; business rules live in services."""
from sqlalchemy import select
from app.database import session
from app.models import Course, Lecture, Practice, Student, Enrollment, Submission


class Repository:
    def __init__(self, model):
        self.model = model

    def get(self, record_id):
        return session().get(self.model, record_id)

    def all(self):
        return list(session().scalars(select(self.model).order_by(self.model.id)))

    def create(self, data):
        record = self.model(**data)
        session().add(record)
        session().flush()
        return record

    def delete(self, record_id):
        record = self.get(record_id)
        if record is not None:
            session().delete(record)
            session().flush()


courses = Repository(Course)
lectures = Repository(Lecture)
practices = Repository(Practice)
students = Repository(Student)
enrollments = Repository(Enrollment)
submissions = Repository(Submission)
