"""add nim column to calon_mahasiswa

Revision ID: 0002_add_nim_column
Revises: 0001_create_pmb_tables
Create Date: 2025-10-31 00:10:00.000000
"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = '0002_add_nim_column'
down_revision = '0001_create_pmb_tables'
branch_labels = None
depends_on = None


def upgrade():
    # Use batch_alter_table for SQLite compatibility
    with op.batch_alter_table('calon_mahasiswa') as batch_op:
        batch_op.add_column(sa.Column('nim', sa.String(length=32), nullable=True))
        batch_op.create_unique_constraint('uq_calon_mahasiswa_nim', ['nim'])


def downgrade():
    with op.batch_alter_table('calon_mahasiswa') as batch_op:
        batch_op.drop_constraint('uq_calon_mahasiswa_nim')
        batch_op.drop_column('nim')
