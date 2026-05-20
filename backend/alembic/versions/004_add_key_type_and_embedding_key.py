"""add key_type to llm_api_keys and embedding_key_id to knowledge_bases

Revision ID: 004
Revises: 003
Create Date: 2026-05-20
"""
from alembic import op
import sqlalchemy as sa


revision = "004"
down_revision = "003"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Add key_type column to llm_api_keys
    with op.batch_alter_table("llm_api_keys", schema=None) as batch_op:
        batch_op.add_column(sa.Column("key_type", sa.String(20), nullable=False, server_default="chat"))

    # Add embedding_key_id column to knowledge_bases with foreign key
    with op.batch_alter_table("knowledge_bases", schema=None) as batch_op:
        batch_op.add_column(sa.Column("embedding_key_id", sa.Integer(), nullable=True))
        batch_op.create_foreign_key("fk_knowledge_bases_embedding_key_id", "llm_api_keys", ["embedding_key_id"], ["id"])


def downgrade() -> None:
    with op.batch_alter_table("knowledge_bases", schema=None) as batch_op:
        batch_op.drop_constraint("fk_knowledge_bases_embedding_key_id", type_="foreignkey")
        batch_op.drop_column("embedding_key_id")

    with op.batch_alter_table("llm_api_keys", schema=None) as batch_op:
        batch_op.drop_column("key_type")
