"""Initial migration

Revision ID: 001
Revises: 
Create Date: 2023-10-25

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
revision = '001'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create extension if using PostgreSQL
    try:
        op.execute('CREATE EXTENSION IF NOT EXISTS vector;')
    except Exception as e:
        print(f"Warning: Could not create pgvector extension: {e}")
    
    # Create students table
    op.create_table('students',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('email', sa.String(), nullable=False),
        sa.Column('password', sa.String(), nullable=False),
        sa.Column('full_name', sa.String(), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=True),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('email')
    )
    
    # Add embedding column if pgvector is available
    if has_pgvector:
        op.add_column('students', sa.Column('embedding', Vector(384), nullable=True))
    
    # Create chat_sessions table
    op.create_table('chat_sessions',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('student_id', sa.Integer(), nullable=False),
        sa.Column('title', sa.String(), nullable=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=True),
        sa.ForeignKeyConstraint(['student_id'], ['students.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    
    # Create chat_messages table
    op.create_table('chat_messages',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('content', sa.Text(), nullable=False),
        sa.Column('is_from_user', sa.Boolean(), nullable=True),
        sa.Column('student_id', sa.Integer(), nullable=False),
        sa.Column('session_id', sa.Integer(), nullable=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=True),
        sa.ForeignKeyConstraint(['session_id'], ['chat_sessions.id'], ),
        sa.ForeignKeyConstraint(['student_id'], ['students.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    
    # Add embedding column if pgvector is available
    if has_pgvector:
        op.add_column('chat_messages', sa.Column('embedding', Vector(384), nullable=True))
    
    # Create academic_records table
    op.create_table('academic_records',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('student_id', sa.Integer(), nullable=False),
        sa.Column('course', sa.String(), nullable=False),
        sa.Column('grade', sa.String(), nullable=False),
        sa.Column('semester', sa.String(), nullable=False),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=True),
        sa.ForeignKeyConstraint(['student_id'], ['students.id'], ),
        sa.PrimaryKeyConstraint('id')
    )


def downgrade() -> None:
    op.drop_table('academic_records')
    op.drop_table('chat_messages')
    op.drop_table('chat_sessions')
    op.drop_table('students')
    
    # Drop extension if using PostgreSQL
    try:
        op.execute('DROP EXTENSION IF EXISTS vector;')
    except Exception as e:
        print(f"Warning: Could not drop pgvector extension: {e}")