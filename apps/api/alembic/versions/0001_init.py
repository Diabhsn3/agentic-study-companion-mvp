"""init

Revision ID: 0001
Revises: 
Create Date: 2026-02-08
"""

from alembic import op
import sqlalchemy as sa

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "users",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("password_hash", sa.String(length=255), nullable=False),
        sa.Column("is_pro", sa.Boolean, default=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_users_email", "users", ["email"], unique=True)

    op.create_table(
        "courses",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("user_id", sa.Integer, sa.ForeignKey("users.id"), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("language", sa.String(length=16), nullable=False),
        sa.Column("exam_format", sa.String(length=32), nullable=False),
        sa.Column("target_difficulty", sa.String(length=32), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_courses_user_id", "courses", ["user_id"])

    op.create_table(
        "files",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("course_id", sa.Integer, sa.ForeignKey("courses.id"), nullable=False),
        sa.Column("kind", sa.String(length=32), nullable=False),
        sa.Column("filename", sa.String(length=255), nullable=False),
        sa.Column("path", sa.String(length=512), nullable=False),
        sa.Column("text_extract_path", sa.String(length=512), nullable=False),
        sa.Column("sha256", sa.String(length=64), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_files_course_id", "files", ["course_id"])
    op.create_index("ix_files_sha256", "files", ["sha256"])

    op.create_table(
        "style_profiles",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("course_id", sa.Integer, sa.ForeignKey("courses.id"), nullable=False),
        sa.Column("sha256_sources", sa.String(length=64), nullable=False),
        sa.Column("json", sa.Text, nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_style_profiles_course_id", "style_profiles", ["course_id"])
    op.create_index("ix_style_profiles_sha256_sources", "style_profiles", ["sha256_sources"])

    op.create_table(
        "mock_exams",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("course_id", sa.Integer, sa.ForeignKey("courses.id"), nullable=False),
        sa.Column("params_json", sa.Text, nullable=False),
        sa.Column("exam_json", sa.Text, nullable=False),
        sa.Column("pdf_path", sa.String(length=512), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_mock_exams_course_id", "mock_exams", ["course_id"])


def downgrade():
    op.drop_index("ix_mock_exams_course_id", table_name="mock_exams")
    op.drop_table("mock_exams")
    op.drop_index("ix_style_profiles_sha256_sources", table_name="style_profiles")
    op.drop_index("ix_style_profiles_course_id", table_name="style_profiles")
    op.drop_table("style_profiles")
    op.drop_index("ix_files_sha256", table_name="files")
    op.drop_index("ix_files_course_id", table_name="files")
    op.drop_table("files")
    op.drop_index("ix_courses_user_id", table_name="courses")
    op.drop_table("courses")
    op.drop_index("ix_users_email", table_name="users")
    op.drop_table("users")
