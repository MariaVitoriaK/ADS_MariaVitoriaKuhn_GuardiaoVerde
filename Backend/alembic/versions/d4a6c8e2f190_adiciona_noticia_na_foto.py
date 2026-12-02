"""adiciona relacionamento da foto com noticias

Revision ID: d4a6c8e2f190
Revises: b2bbe48a1e17
Create Date: 2026-12-02
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "d4a6c8e2f190"
down_revision: Union[str, Sequence[str], None] = "b2bbe48a1e17"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("foto", sa.Column("id_noticia", sa.Integer(), nullable=True))
    op.create_foreign_key(
        "fk_foto_id_noticia",
        "foto",
        "noticia",
        ["id_noticia"],
        ["id_noticia"],
    )


def downgrade() -> None:
    op.drop_constraint("fk_foto_id_noticia", "foto", type_="foreignkey")
    op.drop_column("foto", "id_noticia")
