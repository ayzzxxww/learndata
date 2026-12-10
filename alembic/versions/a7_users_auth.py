"""Add user accounts without modifying existing learning records."""
from alembic import op
import sqlalchemy as sa
revision = "a7_users_auth"
down_revision = "8c3bb2e5ee7f"
branch_labels = None
depends_on = None

def upgrade():
    op.create_table("users",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("email", sa.String(120), nullable=False),
        sa.Column("password_hash", sa.String(255), nullable=False),
        sa.Column("role", sa.String(20), nullable=False),
        sa.Column("is_active", sa.Integer(), nullable=False),
        sa.Column("student_id", sa.Integer(), sa.ForeignKey("students.id", ondelete="RESTRICT"), nullable=False, unique=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("role IN ('student', 'admin')", name="ck_user_role"),
        sa.CheckConstraint("is_active IN (0, 1)", name="ck_user_active"))
    op.create_index("uq_users_email_lower", "users", [sa.text("lower(email)")], unique=True)

def downgrade():
    op.drop_table("users")
