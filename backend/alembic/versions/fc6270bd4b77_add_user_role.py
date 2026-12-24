
"""add user role

Revision ID: fc6270bd4b77
Revises: 503408845225
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "fc6270bd4b77"
down_revision: Union[str, Sequence[str], None] = "503408845225"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "users",
        sa.Column(
            "role",
            sa.String(length=20),
            nullable=False,
            server_default="CANDIDATE",
        ),
    )


def downgrade() -> None:
    op.drop_column("users", "role")
