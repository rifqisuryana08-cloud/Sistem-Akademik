"""create nim_sequence table

Revision ID: 0003_create_nim_sequence
Revises: 0002_add_nim_column
Create Date: 2025-10-31 00:20:00.000000
"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = '0003_create_nim_sequence'
down_revision = '0002_add_nim_column'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        'nim_sequence',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('year', sa.Integer(), nullable=False),
        sa.Column('kode_prodi', sa.String(length=10), nullable=False),
        sa.Column('last_seq', sa.Integer(), nullable=False, server_default='0'),
        sa.UniqueConstraint('year', 'kode_prodi', name='uq_nim_sequence_year_prodi'),
    )


def downgrade():
    op.drop_table('nim_sequence')
