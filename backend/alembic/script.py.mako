"""${message}

Revision ID: ${up_revision}
Revises: ${down_revision | comma,n}
Create Date: ${create_date}

"""
from alembic import op
import sqlalchemy as sa
${imports if imports else ""}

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
revision = ${repr(up_revision)}
down_revision = ${repr(down_revision)}
branch_labels = ${repr(branch_labels)}
depends_on = ${repr(depends_on)}


def upgrade() -> None:
    ${upgrades if upgrades else "pass"}


def downgrade() -> None:
    ${downgrades if downgrades else "pass"}