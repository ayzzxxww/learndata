"""Initial persistent LearnData schema"""
from alembic import op
import sqlalchemy as sa

revision = '8c3bb2e5ee7f'
down_revision = None
branch_labels = None
depends_on = None

def upgrade():
    # Explicit, frozen schema: this migration does not import application models.
    op.create_table('courses',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('title', sa.String(length=100), nullable=False),
    sa.Column('description', sa.String(length=1000), nullable=False),
    sa.Column('level', sa.String(length=20), nullable=False),
    sa.Column('tags', sa.JSON(), nullable=False),
    sa.Column('status', sa.String(length=20), nullable=False),
    sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
    sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
    sa.CheckConstraint("level IN ('beginner','intermediate','advanced')", name='ck_course_level'),
    sa.CheckConstraint("status IN ('draft','published','archived')", name='ck_course_status'),
    sa.PrimaryKeyConstraint('id')
    )
    op.create_table('students',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('name', sa.String(length=60), nullable=False),
    sa.Column('email', sa.String(length=120), nullable=False),
    sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
    sa.PrimaryKeyConstraint('id')
    )
    op.create_table('enrollments',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('student_id', sa.Integer(), nullable=False),
    sa.Column('course_id', sa.Integer(), nullable=False),
    sa.Column('status', sa.String(length=20), nullable=False),
    sa.Column('enrolled_at', sa.DateTime(timezone=True), nullable=False),
    sa.Column('completed_at', sa.DateTime(timezone=True), nullable=True),
    sa.Column('final_score', sa.Float(), nullable=True),
    sa.Column('final_grade', sa.String(length=1), nullable=True),
    sa.CheckConstraint("(status = 'active' AND completed_at IS NULL AND final_score IS NULL AND final_grade IS NULL) OR (status = 'completed' AND completed_at IS NOT NULL AND final_score IS NOT NULL AND final_grade IS NOT NULL AND final_score >= 60 AND final_grade IN ('A','B','C','D'))", name='ck_completion_result'),
    sa.CheckConstraint("status IN ('active','completed')", name='ck_enrollment_status'),
    sa.CheckConstraint('final_score IS NULL OR final_score BETWEEN 0 AND 100', name='ck_final_score'),
    sa.ForeignKeyConstraint(['course_id'], ['courses.id'], ondelete='RESTRICT'),
    sa.ForeignKeyConstraint(['student_id'], ['students.id'], ondelete='RESTRICT'),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('id', 'course_id', name='uq_enrollment_course'),
    sa.UniqueConstraint('id', 'student_id', 'course_id', name='uq_enrollment_owner_course'),
    sa.UniqueConstraint('student_id', 'course_id', name='uq_student_course')
    )
    op.create_index(op.f('ix_enrollments_course_id'), 'enrollments', ['course_id'], unique=False)
    op.create_index(op.f('ix_enrollments_student_id'), 'enrollments', ['student_id'], unique=False)
    op.create_table('lectures',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('course_id', sa.Integer(), nullable=False),
    sa.Column('title', sa.String(length=120), nullable=False),
    sa.Column('content', sa.Text(), nullable=False),
    sa.Column('topics', sa.JSON(), nullable=False),
    sa.Column('files', sa.JSON(), nullable=False),
    sa.Column('order', sa.Integer(), nullable=False),
    sa.Column('duration_minutes', sa.Integer(), nullable=False),
    sa.Column('status', sa.String(length=20), nullable=False),
    sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
    sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
    sa.CheckConstraint("status IN ('draft','published','archived')", name='ck_lecture_status'),
    sa.CheckConstraint('"order" BETWEEN 1 AND 1000', name='ck_lecture_order'),
    sa.CheckConstraint('duration_minutes BETWEEN 1 AND 480', name='ck_lecture_duration'),
    sa.ForeignKeyConstraint(['course_id'], ['courses.id'], ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('course_id', 'order', name='uq_lecture_order'),
    sa.UniqueConstraint('id', 'course_id', name='uq_lecture_course')
    )
    op.create_index(op.f('ix_lectures_course_id'), 'lectures', ['course_id'], unique=False)
    op.create_table('lecture_completions',
    sa.Column('enrollment_id', sa.Integer(), nullable=False),
    sa.Column('lecture_id', sa.Integer(), nullable=False),
    sa.Column('course_id', sa.Integer(), nullable=False),
    sa.Column('completed_at', sa.DateTime(timezone=True), nullable=False),
    sa.ForeignKeyConstraint(['enrollment_id', 'course_id'], ['enrollments.id', 'enrollments.course_id'], name='fk_completion_enrollment', ondelete='CASCADE'),
    sa.ForeignKeyConstraint(['lecture_id', 'course_id'], ['lectures.id', 'lectures.course_id'], name='fk_completion_lecture', ondelete='RESTRICT'),
    sa.PrimaryKeyConstraint('enrollment_id', 'lecture_id')
    )
    op.create_table('practices',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('course_id', sa.Integer(), nullable=False),
    sa.Column('lecture_id', sa.Integer(), nullable=True),
    sa.Column('title', sa.String(length=120), nullable=False),
    sa.Column('description', sa.String(length=2000), nullable=False),
    sa.Column('difficulty', sa.String(length=10), nullable=False),
    sa.Column('max_points', sa.Integer(), nullable=False),
    sa.Column('max_attempts', sa.Integer(), nullable=False),
    sa.Column('tasks', sa.JSON(), nullable=False),
    sa.Column('dataset', sa.String(length=200), nullable=True),
    sa.Column('status', sa.String(length=20), nullable=False),
    sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
    sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
    sa.CheckConstraint("difficulty IN ('easy','medium','hard')", name='ck_practice_difficulty'),
    sa.CheckConstraint("status IN ('draft','published','archived')", name='ck_practice_status'),
    sa.CheckConstraint('max_attempts BETWEEN 1 AND 10', name='ck_practice_attempts'),
    sa.CheckConstraint('max_points BETWEEN 1 AND 100', name='ck_practice_points'),
    sa.ForeignKeyConstraint(['course_id'], ['courses.id'], ondelete='CASCADE'),
    sa.ForeignKeyConstraint(['lecture_id', 'course_id'], ['lectures.id', 'lectures.course_id'], name='fk_practice_lecture_course', ondelete='RESTRICT'),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('id', 'course_id', name='uq_practice_course')
    )
    op.create_index(op.f('ix_practices_course_id'), 'practices', ['course_id'], unique=False)
    op.create_table('submissions',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('enrollment_id', sa.Integer(), nullable=False),
    sa.Column('student_id', sa.Integer(), nullable=False),
    sa.Column('course_id', sa.Integer(), nullable=False),
    sa.Column('practice_id', sa.Integer(), nullable=False),
    sa.Column('attempt', sa.Integer(), nullable=False),
    sa.Column('answer', sa.Text(), nullable=False),
    sa.Column('notebook_url', sa.String(length=500), nullable=True),
    sa.Column('status', sa.String(length=20), nullable=False),
    sa.Column('score', sa.Float(), nullable=True),
    sa.Column('feedback', sa.String(length=1000), nullable=True),
    sa.Column('submitted_at', sa.DateTime(timezone=True), nullable=False),
    sa.Column('graded_at', sa.DateTime(timezone=True), nullable=True),
    sa.CheckConstraint("(status = 'submitted' AND score IS NULL AND graded_at IS NULL) OR (status = 'graded' AND score IS NOT NULL AND score >= 0 AND score <= 100 AND graded_at IS NOT NULL)", name='ck_submission_grade'),
    sa.CheckConstraint('attempt BETWEEN 1 AND 10', name='ck_submission_attempt'),
    sa.ForeignKeyConstraint(['enrollment_id', 'student_id', 'course_id'], ['enrollments.id', 'enrollments.student_id', 'enrollments.course_id'], name='fk_submission_enrollment', ondelete='CASCADE'),
    sa.ForeignKeyConstraint(['practice_id', 'course_id'], ['practices.id', 'practices.course_id'], name='fk_submission_practice', ondelete='RESTRICT'),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('enrollment_id', 'practice_id', 'attempt', name='uq_submission_attempt')
    )
    op.create_index(op.f('ix_submissions_enrollment_id'), 'submissions', ['enrollment_id'], unique=False)
    op.create_index(op.f('ix_submissions_practice_id'), 'submissions', ['practice_id'], unique=False)
    op.create_index(op.f('ix_submissions_student_id'), 'submissions', ['student_id'], unique=False)
    op.create_index('uq_pending_submission', 'submissions', ['enrollment_id', 'practice_id'], unique=True, postgresql_where=sa.text("status = 'submitted'"), sqlite_where=sa.text("status = 'submitted'"))

    op.create_index('uq_courses_title_lower', 'courses', [sa.text('lower(title)')], unique=True)
    op.create_index('uq_student_email_lower', 'students', [sa.text('lower(email)')], unique=True)
    op.create_index('uq_practice_title_lower', 'practices', ['course_id', sa.text('lower(title)')], unique=True)


def downgrade():
    # Explicit, frozen schema: this migration does not import application models.
    op.drop_index('uq_pending_submission', table_name='submissions', postgresql_where=sa.text("status = 'submitted'"), sqlite_where=sa.text("status = 'submitted'"))
    op.drop_index(op.f('ix_submissions_student_id'), table_name='submissions')
    op.drop_index(op.f('ix_submissions_practice_id'), table_name='submissions')
    op.drop_index(op.f('ix_submissions_enrollment_id'), table_name='submissions')
    op.drop_table('submissions')
    op.drop_index(op.f('ix_practices_course_id'), table_name='practices')
    op.drop_table('practices')
    op.drop_table('lecture_completions')
    op.drop_index(op.f('ix_lectures_course_id'), table_name='lectures')
    op.drop_table('lectures')
    op.drop_index(op.f('ix_enrollments_student_id'), table_name='enrollments')
    op.drop_index(op.f('ix_enrollments_course_id'), table_name='enrollments')
    op.drop_table('enrollments')
    op.drop_table('students')
    op.drop_table('courses')

