"""create notes table and migrate existing notes

Revision ID: 0003_notes_table
Revises: 0002_add_notes
Create Date: 2026-03-25 23:30:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
import sqlmodel


# revision identifiers, used by Alembic.
revision: str = '0003_notes_table'
down_revision: Union[str, None] = '0002_add_notes'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Create notes table
    op.create_table(
        'notes',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('patient_id', sa.Integer(), nullable=True),
        sa.Column('study_id', sa.Integer(), nullable=True),
        sa.Column('content', sa.String(length=5000), nullable=False),
        sa.Column('created_by_id', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['created_by_id'], ['users.id'], ),
        sa.ForeignKeyConstraint(['patient_id'], ['patients.id'], ),
        sa.ForeignKeyConstraint(['study_id'], ['studies.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_notes_patient_id'), 'notes', ['patient_id'], unique=False)
    op.create_index(op.f('ix_notes_study_id'), 'notes', ['study_id'], unique=False)
    
    # Migrate existing patient notes
    # Get the first admin user to use as created_by (for legacy notes)
    connection = op.get_bind()
    admin_user = connection.execute(
        sa.text("SELECT id FROM users WHERE role = 'admin' ORDER BY id LIMIT 1")
    ).fetchone()
    
    if admin_user:
        admin_id = admin_user[0]
        
        # Migrate patient notes
        connection.execute(
            sa.text("""
                INSERT INTO notes (patient_id, content, created_by_id, created_at)
                SELECT id, notes, :admin_id, created_at
                FROM patients
                WHERE notes IS NOT NULL AND notes != ''
            """),
            {"admin_id": admin_id}
        )
        
        # Migrate study notes
        connection.execute(
            sa.text("""
                INSERT INTO notes (study_id, content, created_by_id, created_at)
                SELECT id, notes, :admin_id, created_at
                FROM studies
                WHERE notes IS NOT NULL AND notes != ''
            """),
            {"admin_id": admin_id}
        )
    
    # Drop old notes columns
    op.drop_column('patients', 'notes')
    op.drop_column('studies', 'notes')


def downgrade() -> None:
    # Re-add notes columns
    op.add_column('patients', sa.Column('notes', sa.String(length=2000), nullable=True))
    op.add_column('studies', sa.Column('notes', sa.String(length=2000), nullable=True))
    
    # Migrate first note back to the entity (losing additional notes)
    connection = op.get_bind()
    
    # Migrate patient notes back (only the first note per patient)
    connection.execute(
        sa.text("""
            UPDATE patients p
            SET notes = n.content
            FROM (
                SELECT DISTINCT ON (patient_id) patient_id, content
                FROM notes
                WHERE patient_id IS NOT NULL
                ORDER BY patient_id, created_at DESC
            ) n
            WHERE p.id = n.patient_id
        """)
    )
    
    # Migrate study notes back (only the first note per study)
    connection.execute(
        sa.text("""
            UPDATE studies s
            SET notes = n.content
            FROM (
                SELECT DISTINCT ON (study_id) study_id, content
                FROM notes
                WHERE study_id IS NOT NULL
                ORDER BY study_id, created_at DESC
            ) n
            WHERE s.id = n.study_id
        """)
    )
    
    # Drop notes table
    op.drop_index(op.f('ix_notes_study_id'), table_name='notes')
    op.drop_index(op.f('ix_notes_patient_id'), table_name='notes')
    op.drop_table('notes')
