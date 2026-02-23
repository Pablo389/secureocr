"""rename jobstage OUTPUT to EXPORT

Revision ID: 0fe59576a01a
Revises: 1297c706d6a4
Create Date: 2026-02-23 14:43:25.529284

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '0fe59576a01a'
down_revision: Union[str, Sequence[str], None] = '1297c706d6a4'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("ALTER TYPE jobstage RENAME VALUE 'OUTPUT' TO 'EXPORT'")


def downgrade() -> None:
    """Downgrade schema."""
    pass
