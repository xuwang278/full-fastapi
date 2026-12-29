"""add content column to posts

Revision ID: 8338ed24e31f
Revises: 3b4ce72b1de1
Create Date: 2026-12-28 16:45:20.943040

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = "8338ed24e31f"
down_revision: Union[str, Sequence[str], None] = "3b4ce72b1de1"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column("posts", sa.Column("content", sa.String(), nullable=True))


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column("posts", "content")
