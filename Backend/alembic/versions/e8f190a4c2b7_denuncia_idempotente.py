"""adiciona chave idempotente para denúncias

Revision ID: e8f190a4c2b7
Revises: d4a6c8e2f190
Create Date: 2026-12-02
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "e8f190a4c2b7"
down_revision: Union[str, Sequence[str], None] = "d4a6c8e2f190"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("denuncia", sa.Column("id_cliente", sa.String(length=64), nullable=True))
    op.create_unique_constraint(
        "uq_denuncia_user_client",
        "denuncia",
        ["id_usuario", "id_cliente"],
    )


def downgrade() -> None:
    op.drop_constraint("uq_denuncia_user_client", "denuncia", type_="unique")
    op.drop_column("denuncia", "id_cliente")
