"""add fk to posts table

Revision ID: f248cbe3bb8b
Revises: 6f78193f4486
Create Date: 2026-12-28 16:58:20.594885

"""

from typing import Sequence, Union
from weakref import ref

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = "f248cbe3bb8b"
down_revision: Union[str, Sequence[str], None] = "6f78193f4486"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column("posts", sa.Column("owner_id", sa.Integer(), nullable=False))
    op.create_foreign_key(
        "posts_users_fkey",
        source_table="posts",
        referent_table="users",
        local_cols=["owner_id"],
        remote_cols=["id"],
        ondelete="CASCADE",
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_constraint("posts_users_fkey", table_name="posts", type_="foreignkey")
    op.drop_column("posts", "owner_id")
