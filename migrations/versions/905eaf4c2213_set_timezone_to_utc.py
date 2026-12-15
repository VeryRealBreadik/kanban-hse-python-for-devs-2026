"""Set timezone to UTC

Revision ID: 905eaf4c2213
Revises:
Create Date: 2026-12-15 20:16:03.013975

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "905eaf4c2213"
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def get_database_name() -> str:
    connection = op.get_bind()

    database_name = connection.scalar(
        sa.text("SELECT current_database()"),
    )

    return connection.dialect.identifier_preparer.quote(
        database_name,
    )


def upgrade() -> None:
    database_name = get_database_name()

    op.execute(
        f"ALTER DATABASE {database_name} SET timezone TO 'UTC'",
    )


def downgrade() -> None:
    database_name = get_database_name()

    op.execute(
        f"ALTER DATABASE {database_name} RESET timezone",
    )
