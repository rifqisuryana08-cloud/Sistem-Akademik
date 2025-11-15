"""create pmb tables

Revision ID: 0001_create_pmb_tables
Revises: 
Create Date: 2025-10-31 00:00:00.000000
"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = '0001_create_pmb_tables'
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    # Create program_studi table
    op.create_table(
        'program_studi',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('kode', sa.String(length=3), nullable=False),
        sa.Column('nama', sa.String(length=255), nullable=False),
        sa.Column('fakultas', sa.String(length=255), nullable=False),
    )

    # Define enums (use native_enum=False for SQLite portability)
    jalur_enum = sa.Enum('SNBP', 'SNBT', 'Mandiri', name='jalur_masuk', native_enum=False)
    status_enum = sa.Enum('pending', 'approved', 'rejected', name='pmb_status', native_enum=False)

    # Create calon_mahasiswa table with constraints
    # Phone constraint: accept numbers starting with +62 or 0, basic length check, and only digits/optional leading +
    phone_check = "((phone LIKE '+62%' AND phone GLOB '+[0-9]*' AND length(replace(phone,'+','')) BETWEEN 10 AND 13) OR (phone LIKE '0%' AND phone GLOB '[0-9]*' AND length(phone) BETWEEN 10 AND 13))"
    # Email constraint: simple presence of '@' and a dot after it (basic validation)
    email_check = "(email LIKE '%_@_%._%')"

    op.create_table(
        'calon_mahasiswa',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('nama_lengkap', sa.String(length=255), nullable=False),
        sa.Column('email', sa.String(length=320), nullable=False),
        sa.Column('phone', sa.String(length=32), nullable=False),
        sa.Column('tanggal_lahir', sa.Date(), nullable=True),
        sa.Column('alamat', sa.Text(), nullable=True),
        sa.Column('program_studi_id', sa.Integer(), sa.ForeignKey('program_studi.id'), nullable=True),
        sa.Column('jalur_masuk', jalur_enum, nullable=False),
        sa.Column('status', status_enum, nullable=False, server_default='pending'),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.Column('approved_at', sa.DateTime(), nullable=True),
        sa.UniqueConstraint('email', name='uq_calon_mahasiswa_email'),
        sa.CheckConstraint(phone_check, name='ck_calon_mahasiswa_phone_format'),
        sa.CheckConstraint(email_check, name='ck_calon_mahasiswa_email_basic'),
    )


def downgrade():
    op.drop_table('calon_mahasiswa')
    op.drop_table('program_studi')
    # drop enums if necessary (most DBs will handle these automatically on drop)
    try:
        sa.Enum(name='jalur_masuk').drop(op.get_bind(), checkfirst=True)
    except Exception:
        pass
    try:
        sa.Enum(name='pmb_status').drop(op.get_bind(), checkfirst=True)
    except Exception:
        pass
