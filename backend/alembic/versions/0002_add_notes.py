"""add notes fields and remove accession_number

Revision ID: 0002_add_notes
Revises: 0001_initial
Create Date: 2026-03-25 23:15:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '0002_add_notes'
down_revision: Union[str, None] = '0001_initial'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Add notes column to patients table
    op.add_column('patients', sa.Column('notes', sa.String(length=2000), nullable=True))
    
    # Add notes column to studies table
    op.add_column('studies', sa.Column('notes', sa.String(length=2000), nullable=True))
    
    # Remove accession_number column from studies table
    op.drop_column('studies', 'accession_number')


def downgrade() -> None:
    # Reverse the changes
    op.add_column('studies', sa.Column('accession_number', sa.String(length=64), nullable=True))
    
    op.drop_column('studies', 'notes')
    
    op.drop_column('patients', 'notes')
