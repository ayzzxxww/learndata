"""Persist learner gamification and Python drafts."""
from alembic import op
import sqlalchemy as sa

revision = "b2_learning_experience"
down_revision = "a7_users_auth"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "gamification_profiles",
        sa.Column("student_id", sa.Integer(), sa.ForeignKey("students.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("total_xp", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("current_streak", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("longest_streak", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("last_active_date", sa.Date(), nullable=True),
    )
    op.create_table(
        "gamification_events",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("student_id", sa.Integer(), sa.ForeignKey("students.id", ondelete="CASCADE"), nullable=False),
        sa.Column("event_key", sa.String(160), nullable=False),
        sa.Column("kind", sa.String(30), nullable=False),
        sa.Column("xp", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("student_id", "event_key", name="uq_gamification_event_key"),
    )
    op.create_index("ix_gamification_events_student_id", "gamification_events", ["student_id"])
    op.create_table(
        "python_drafts",
        sa.Column("student_id", sa.Integer(), sa.ForeignKey("students.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("lesson_key", sa.String(100), primary_key=True),
        sa.Column("code", sa.Text(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )


def downgrade():
    op.drop_table("python_drafts")
    op.drop_index("ix_gamification_events_student_id", table_name="gamification_events")
    op.drop_table("gamification_events")
    op.drop_table("gamification_profiles")
