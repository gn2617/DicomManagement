"""Initial migration — creates all tables."""
from alembic import op
import sqlalchemy as sa


# revision identifiers
revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # users
    op.create_table(
        "users",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("username", sa.String(64), nullable=False, unique=True),
        sa.Column("email", sa.String(128), nullable=False, unique=True),
        sa.Column("hashed_password", sa.String(256), nullable=False),
        sa.Column("role", sa.String(32), nullable=False, server_default="viewer"),
        sa.Column("is_active", sa.Boolean, nullable=False, server_default=sa.true()),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_users_username", "users", ["username"])
    op.create_index("ix_users_email", "users", ["email"])

    # patients
    op.create_table(
        "patients",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("patient_id", sa.String(64), nullable=False, unique=True),
        sa.Column("patient_name", sa.String(256)),
        sa.Column("birth_date", sa.Date),
        sa.Column("sex", sa.String(4)),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_patients_patient_id", "patients", ["patient_id"])

    # studies
    op.create_table(
        "studies",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("patient_id", sa.Integer, sa.ForeignKey("patients.id"), index=True),
        sa.Column("study_instance_uid", sa.String(128), nullable=False, unique=True),
        sa.Column("study_date", sa.Date),
        sa.Column("study_time", sa.String(16)),
        sa.Column("study_description", sa.String(256)),
        sa.Column("accession_number", sa.String(64)),
        sa.Column("referring_physician", sa.String(256)),
        sa.Column("is_deleted", sa.Boolean, nullable=False, server_default=sa.false()),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_studies_study_instance_uid", "studies", ["study_instance_uid"])

    # series
    op.create_table(
        "series",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("study_id", sa.Integer, sa.ForeignKey("studies.id"), index=True),
        sa.Column("series_instance_uid", sa.String(128), nullable=False, unique=True),
        sa.Column("modality", sa.String(16)),
        sa.Column("series_number", sa.Integer),
        sa.Column("series_description", sa.String(256)),
        sa.Column("series_date", sa.Date),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_series_series_instance_uid", "series", ["series_instance_uid"])

    # instances
    op.create_table(
        "instances",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("series_id", sa.Integer, sa.ForeignKey("series.id"), index=True),
        sa.Column("sop_instance_uid", sa.String(128), nullable=False, unique=True),
        sa.Column("sop_class_uid", sa.String(128)),
        sa.Column("instance_number", sa.Integer),
        sa.Column("rows", sa.Integer),
        sa.Column("columns", sa.Integer),
        sa.Column("window_center", sa.Float),
        sa.Column("window_width", sa.Float),
        sa.Column("file_path", sa.String(512), nullable=False),
        sa.Column("thumbnail_path", sa.String(512)),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_instances_sop_instance_uid", "instances", ["sop_instance_uid"])


def downgrade() -> None:
    op.drop_table("instances")
    op.drop_table("series")
    op.drop_table("studies")
    op.drop_table("patients")
    op.drop_table("users")
