"""Add student_id to document_chunks

Revision ID: 1a948eb84c12
Revises: 682bd5792d27
Create Date: 2025-08-27 14:16:39.490322

"""
from alembic import op
import sqlalchemy as sa


# Support for pgvector extension
from sqlalchemy.dialects.postgresql import ARRAY, BIGINT
import sqlalchemy

# Try to import pgvector if available
try:
    from pgvector.sqlalchemy import Vector
    has_pgvector = True
except ImportError:
    has_pgvector = False
    Vector = None

# revision identifiers, used by Alembic.
revision = '1a948eb84c12'
down_revision = '682bd5792d27'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Add student_id column to document_chunks table
    op.add_column('document_chunks', sa.Column('student_id', sa.Integer(), nullable=True))
    op.create_foreign_key(None, 'document_chunks', 'students', ['student_id'], ['id'])


def downgrade() -> None:
    # Remove student_id column from document_chunks table
    op.drop_constraint(None, 'document_chunks', type_='foreignkey')
    op.drop_column('document_chunks', 'student_id')