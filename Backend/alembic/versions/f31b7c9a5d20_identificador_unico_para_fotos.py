"""adiciona checksum e unicidade às fotos de denúncia

Revision ID: f31b7c9a5d20
Revises: e8f190a4c2b7
Create Date: 2026-12-02
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "f31b7c9a5d20"
down_revision: Union[str, Sequence[str], None] = "e8f190a4c2b7"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("foto", sa.Column("checksum", sa.String(length=64), nullable=True))
    op.create_unique_constraint(
        "uq_foto_report_checksum",
        "foto",
        ["id_denuncia", "checksum"],
    )


def downgrade() -> None:
    op.drop_constraint("uq_foto_report_checksum", "foto", type_="unique")
    op.drop_column("foto", "checksum")
