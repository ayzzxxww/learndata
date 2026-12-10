BEGIN;

CREATE TABLE alembic_version (
    version_num VARCHAR(32) NOT NULL, 
    CONSTRAINT alembic_version_pkc PRIMARY KEY (version_num)
);

-- Running upgrade  -> 8c3bb2e5ee7f

CREATE TABLE courses (
    id SERIAL NOT NULL, 
    title VARCHAR(100) NOT NULL, 
    description VARCHAR(1000) NOT NULL, 
    level VARCHAR(20) NOT NULL, 
    tags JSON NOT NULL, 
    status VARCHAR(20) NOT NULL, 
    created_at TIMESTAMP WITH TIME ZONE NOT NULL, 
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL, 
    PRIMARY KEY (id), 
    CONSTRAINT ck_course_level CHECK (level IN ('beginner','intermediate','advanced')), 
    CONSTRAINT ck_course_status CHECK (status IN ('draft','published','archived'))
);

CREATE TABLE students (
    id SERIAL NOT NULL, 
    name VARCHAR(60) NOT NULL, 
    email VARCHAR(120) NOT NULL, 
    created_at TIMESTAMP WITH TIME ZONE NOT NULL, 
    PRIMARY KEY (id)
);

CREATE TABLE enrollments (
    id SERIAL NOT NULL, 
    student_id INTEGER NOT NULL, 
    course_id INTEGER NOT NULL, 
    status VARCHAR(20) NOT NULL, 
    enrolled_at TIMESTAMP WITH TIME ZONE NOT NULL, 
    completed_at TIMESTAMP WITH TIME ZONE, 
    final_score FLOAT, 
    final_grade VARCHAR(1), 
    PRIMARY KEY (id), 
    CONSTRAINT ck_completion_result CHECK ((status = 'active' AND completed_at IS NULL AND final_score IS NULL AND final_grade IS NULL) OR (status = 'completed' AND completed_at IS NOT NULL AND final_score IS NOT NULL AND final_grade IS NOT NULL AND final_score >= 60 AND final_grade IN ('A','B','C','D'))), 
    CONSTRAINT ck_enrollment_status CHECK (status IN ('active','completed')), 
    CONSTRAINT ck_final_score CHECK (final_score IS NULL OR final_score BETWEEN 0 AND 100), 
    FOREIGN KEY(course_id) REFERENCES courses (id) ON DELETE RESTRICT, 
    FOREIGN KEY(student_id) REFERENCES students (id) ON DELETE RESTRICT, 
    CONSTRAINT uq_enrollment_course UNIQUE (id, course_id), 
    CONSTRAINT uq_enrollment_owner_course UNIQUE (id, student_id, course_id), 
    CONSTRAINT uq_student_course UNIQUE (student_id, course_id)
);

CREATE INDEX ix_enrollments_course_id ON enrollments (course_id);

CREATE INDEX ix_enrollments_student_id ON enrollments (student_id);

CREATE TABLE lectures (
    id SERIAL NOT NULL, 
    course_id INTEGER NOT NULL, 
    title VARCHAR(120) NOT NULL, 
    content TEXT NOT NULL, 
    topics JSON NOT NULL, 
    files JSON NOT NULL, 
    "order" INTEGER NOT NULL, 
    duration_minutes INTEGER NOT NULL, 
    status VARCHAR(20) NOT NULL, 
    created_at TIMESTAMP WITH TIME ZONE NOT NULL, 
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL, 
    PRIMARY KEY (id), 
    CONSTRAINT ck_lecture_status CHECK (status IN ('draft','published','archived')), 
    CONSTRAINT ck_lecture_order CHECK ("order" BETWEEN 1 AND 1000), 
    CONSTRAINT ck_lecture_duration CHECK (duration_minutes BETWEEN 1 AND 480), 
    FOREIGN KEY(course_id) REFERENCES courses (id) ON DELETE CASCADE, 
    CONSTRAINT uq_lecture_order UNIQUE (course_id, "order"), 
    CONSTRAINT uq_lecture_course UNIQUE (id, course_id)
);

CREATE INDEX ix_lectures_course_id ON lectures (course_id);

CREATE TABLE lecture_completions (
    enrollment_id INTEGER NOT NULL, 
    lecture_id INTEGER NOT NULL, 
    course_id INTEGER NOT NULL, 
    completed_at TIMESTAMP WITH TIME ZONE NOT NULL, 
    PRIMARY KEY (enrollment_id, lecture_id), 
    CONSTRAINT fk_completion_enrollment FOREIGN KEY(enrollment_id, course_id) REFERENCES enrollments (id, course_id) ON DELETE CASCADE, 
    CONSTRAINT fk_completion_lecture FOREIGN KEY(lecture_id, course_id) REFERENCES lectures (id, course_id) ON DELETE RESTRICT
);

CREATE TABLE practices (
    id SERIAL NOT NULL, 
    course_id INTEGER NOT NULL, 
    lecture_id INTEGER, 
    title VARCHAR(120) NOT NULL, 
    description VARCHAR(2000) NOT NULL, 
    difficulty VARCHAR(10) NOT NULL, 
    max_points INTEGER NOT NULL, 
    max_attempts INTEGER NOT NULL, 
    tasks JSON NOT NULL, 
    dataset VARCHAR(200), 
    status VARCHAR(20) NOT NULL, 
    created_at TIMESTAMP WITH TIME ZONE NOT NULL, 
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL, 
    PRIMARY KEY (id), 
    CONSTRAINT ck_practice_difficulty CHECK (difficulty IN ('easy','medium','hard')), 
    CONSTRAINT ck_practice_status CHECK (status IN ('draft','published','archived')), 
    CONSTRAINT ck_practice_attempts CHECK (max_attempts BETWEEN 1 AND 10), 
    CONSTRAINT ck_practice_points CHECK (max_points BETWEEN 1 AND 100), 
    FOREIGN KEY(course_id) REFERENCES courses (id) ON DELETE CASCADE, 
    CONSTRAINT fk_practice_lecture_course FOREIGN KEY(lecture_id, course_id) REFERENCES lectures (id, course_id) ON DELETE RESTRICT, 
    CONSTRAINT uq_practice_course UNIQUE (id, course_id)
);

CREATE INDEX ix_practices_course_id ON practices (course_id);

CREATE TABLE submissions (
    id SERIAL NOT NULL, 
    enrollment_id INTEGER NOT NULL, 
    student_id INTEGER NOT NULL, 
    course_id INTEGER NOT NULL, 
    practice_id INTEGER NOT NULL, 
    attempt INTEGER NOT NULL, 
    answer TEXT NOT NULL, 
    notebook_url VARCHAR(500), 
    status VARCHAR(20) NOT NULL, 
    score FLOAT, 
    feedback VARCHAR(1000), 
    submitted_at TIMESTAMP WITH TIME ZONE NOT NULL, 
    graded_at TIMESTAMP WITH TIME ZONE, 
    PRIMARY KEY (id), 
    CONSTRAINT ck_submission_grade CHECK ((status = 'submitted' AND score IS NULL AND graded_at IS NULL) OR (status = 'graded' AND score IS NOT NULL AND score >= 0 AND score <= 100 AND graded_at IS NOT NULL)), 
    CONSTRAINT ck_submission_attempt CHECK (attempt BETWEEN 1 AND 10), 
    CONSTRAINT fk_submission_enrollment FOREIGN KEY(enrollment_id, student_id, course_id) REFERENCES enrollments (id, student_id, course_id) ON DELETE CASCADE, 
    CONSTRAINT fk_submission_practice FOREIGN KEY(practice_id, course_id) REFERENCES practices (id, course_id) ON DELETE RESTRICT, 
    CONSTRAINT uq_submission_attempt UNIQUE (enrollment_id, practice_id, attempt)
);

CREATE INDEX ix_submissions_enrollment_id ON submissions (enrollment_id);

CREATE INDEX ix_submissions_practice_id ON submissions (practice_id);

CREATE INDEX ix_submissions_student_id ON submissions (student_id);

CREATE UNIQUE INDEX uq_pending_submission ON submissions (enrollment_id, practice_id) WHERE status = 'submitted';

CREATE UNIQUE INDEX uq_courses_title_lower ON courses (lower(title));

CREATE UNIQUE INDEX uq_student_email_lower ON students (lower(email));

CREATE UNIQUE INDEX uq_practice_title_lower ON practices (course_id, lower(title));

INSERT INTO alembic_version (version_num) VALUES ('8c3bb2e5ee7f') RETURNING alembic_version.version_num;

-- Running upgrade 8c3bb2e5ee7f -> a7_users_auth

CREATE TABLE users (
    id SERIAL NOT NULL, 
    email VARCHAR(120) NOT NULL, 
    password_hash VARCHAR(255) NOT NULL, 
    role VARCHAR(20) NOT NULL, 
    is_active INTEGER NOT NULL, 
    student_id INTEGER NOT NULL, 
    created_at TIMESTAMP WITH TIME ZONE NOT NULL, 
    PRIMARY KEY (id), 
    CONSTRAINT ck_user_role CHECK (role IN ('student', 'admin')), 
    CONSTRAINT ck_user_active CHECK (is_active IN (0, 1)), 
    UNIQUE (student_id), 
    FOREIGN KEY(student_id) REFERENCES students (id) ON DELETE RESTRICT
);

CREATE UNIQUE INDEX uq_users_email_lower ON users (lower(email));

UPDATE alembic_version SET version_num='a7_users_auth' WHERE alembic_version.version_num = '8c3bb2e5ee7f';

COMMIT;

