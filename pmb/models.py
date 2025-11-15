from datetime import datetime
from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    Date,
    DateTime,
    Enum,
    ForeignKey,
    UniqueConstraint,
)
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()


class ProgramStudi(Base):
    __tablename__ = 'program_studi'

    id = Column(Integer, primary_key=True)
    kode = Column(String(3), nullable=False)
    nama = Column(String(255), nullable=False)
    fakultas = Column(String(255), nullable=False)

    def __repr__(self):
        return f"<ProgramStudi(id={self.id!r}, kode={self.kode!r}, nama={self.nama!r})>"


class CalonMahasiswa(Base):
    __tablename__ = 'calon_mahasiswa'

    JALUR_CHOICES = ('SNBP', 'SNBT', 'Mandiri')
    STATUS_CHOICES = ('pending', 'approved', 'rejected')

    id = Column(Integer, primary_key=True)
    nama_lengkap = Column(String(255), nullable=False)
    email = Column(String(320), nullable=False, unique=True)
    phone = Column(String(32), nullable=False)
    nim = Column(String(32), nullable=True, unique=True)
    tanggal_lahir = Column(Date, nullable=True)
    alamat = Column(Text, nullable=True)
    program_studi_id = Column(Integer, ForeignKey('program_studi.id'), nullable=True)
    jalur_masuk = Column(Enum(*JALUR_CHOICES, name='jalur_masuk', native_enum=False), nullable=False)
    status = Column(Enum(*STATUS_CHOICES, name='pmb_status', native_enum=False), nullable=False, server_default='pending')
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    approved_at = Column(DateTime, nullable=True)

    program_studi = relationship('ProgramStudi', backref='calon_mahasiswa')

    def __repr__(self):
        return f"<CalonMahasiswa(id={self.id!r}, nama={self.nama_lengkap!r}, email={self.email!r})>"


class NIMSequence(Base):
    __tablename__ = 'nim_sequence'

    id = Column(Integer, primary_key=True)
    year = Column(Integer, nullable=False)
    kode_prodi = Column(String(10), nullable=False)
    last_seq = Column(Integer, nullable=False, default=0)

    __table_args__ = (
        # ensure one row per (year, kode_prodi)
        UniqueConstraint('year', 'kode_prodi', name='uq_nim_sequence_year_prodi'),
    )

    def __repr__(self):
        return f"<NIMSequence(year={self.year}, kode_prodi={self.kode_prodi}, last_seq={self.last_seq})>"
