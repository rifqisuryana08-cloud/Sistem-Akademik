from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy import create_engine, func, and_
from sqlalchemy.orm import sessionmaker, Session
from datetime import datetime, date, UTC
from typing import List, Dict
from pydantic import BaseModel
import re

from . import models, schemas

class PMBStats(BaseModel):
    total_pendaftar: int
    per_jalur: dict[str, int]
    per_prodi: dict[str, int]
    per_status: dict[str, int]
from .utils import generate_nim

DATABASE_URL = "sqlite:///db.sqlite3"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

app = FastAPI(title="PMB API")

# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# basic validators
PHONE_RE = re.compile(r'^(?:\+62|0)\d{9,12}$')
EMAIL_RE = re.compile(r'^[^@\s]+@[^@\s]+\.[^@\s]+$')


@app.post('/register', response_model=schemas.CalonResponse, status_code=status.HTTP_201_CREATED)
def register(calon: schemas.CalonCreate, db: Session = Depends(get_db)):
    # validate phone
    if not PHONE_RE.match(calon.phone):
        raise HTTPException(status_code=400, detail='Invalid phone format. Use +62... or 0... with 10-13 digits')
    # validate email
    if not EMAIL_RE.match(calon.email):
        raise HTTPException(status_code=400, detail='Invalid email format')

    # check program studi exists if provided
    if calon.program_studi_id is not None:
        prog = db.query(models.ProgramStudi).filter_by(id=calon.program_studi_id).first()
        if not prog:
            raise HTTPException(status_code=400, detail='program_studi_id not found')

    # unique email
    existing = db.query(models.CalonMahasiswa).filter_by(email=calon.email).first()
    if existing:
        raise HTTPException(status_code=409, detail='Email already registered')

    obj = models.CalonMahasiswa(
        nama_lengkap=calon.nama_lengkap,
        email=calon.email,
        phone=calon.phone,
        tanggal_lahir=calon.tanggal_lahir,
        alamat=calon.alamat,
        program_studi_id=calon.program_studi_id,
        jalur_masuk=calon.jalur_masuk,
        status='pending',
        created_at=datetime.now(UTC),
    )
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


@app.put('/approve/{id}', status_code=200)
def approve(id: int, db: Session = Depends(get_db)):
    calon = db.query(models.CalonMahasiswa).filter_by(id=id).first()
    if not calon:
        raise HTTPException(status_code=404, detail='Calon mahasiswa not found')
    if calon.status == 'approved':
        raise HTTPException(status_code=409, detail='Calon mahasiswa already approved')

    # need program studi
    if not calon.program_studi_id:
        raise HTTPException(status_code=400, detail='program_studi_id is required to generate NIM')
    prog = db.query(models.ProgramStudi).filter_by(id=calon.program_studi_id).first()
    if not prog:
        raise HTTPException(status_code=400, detail='program_studi_id not found')

    # generate NIM using sequence table (thread-safe)
    now = datetime.now(UTC)
    year = now.year
    nim = generate_nim(year, prog.kode, db)

    # set fields
    calon.status = 'approved'
    calon.approved_at = now
    calon.nim = nim
    db.add(calon)
    db.commit()
    db.refresh(calon)
    return {"nim": nim}


@app.get('/status/{id}', response_model=schemas.CalonResponse)
def get_status(id: int, db: Session = Depends(get_db)):
    calon = db.query(models.CalonMahasiswa).filter_by(id=id).first()
    if not calon:
        raise HTTPException(status_code=404, detail='Calon mahasiswa not found')
    return calon

@app.get('/stats', response_model=PMBStats)
def get_stats(db: Session = Depends(get_db)):
    """
    Get PMB statistics dashboard:
    - Total number of registrants
    - Breakdown by jalur masuk (SNBP/SNBT/Mandiri)
    - Breakdown by program studi
    - Breakdown by status (pending/approved/rejected)
    """
    # Total pendaftar
    total = db.query(func.count(models.CalonMahasiswa.id)).scalar()

    # Per jalur masuk
    per_jalur = dict(
        db.query(
            models.CalonMahasiswa.jalur_masuk,
            func.count(models.CalonMahasiswa.id)
        )
        .group_by(models.CalonMahasiswa.jalur_masuk)
        .all()
    )

    # Per program studi
    per_prodi = dict(
        db.query(
            models.ProgramStudi.nama,
            func.count(models.CalonMahasiswa.id)
        )
        .outerjoin(models.CalonMahasiswa)
        .group_by(models.ProgramStudi.nama)
        .all()
    )

    # Per status
    per_status = dict(
        db.query(
            models.CalonMahasiswa.status,
            func.count(models.CalonMahasiswa.id)
        )
        .group_by(models.CalonMahasiswa.status)
        .all()
    )

    return {
        "total_pendaftar": total,
        "per_jalur": per_jalur,
        "per_prodi": per_prodi,
        "per_status": per_status
    }
