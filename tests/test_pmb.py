import json
from datetime import datetime, UTC

import pytest
from pmb import models


def create_program(db_session, kode='ABC', nama='Teknik Informatika', fakultas='Fakultas Teknik'):
    prog = models.ProgramStudi(kode=kode, nama=nama, fakultas=fakultas)
    db_session.add(prog)
    db_session.commit()
    db_session.refresh(prog)
    return prog


def test_register_success(client):
    payload = {
        "nama_lengkap": "Budi Santoso",
        "email": "budi@example.com",
        "phone": "+628123456789",
        "tanggal_lahir": "2000-01-01",
        "alamat": "Jl. Merdeka 1",
        "jalur_masuk": "SNBP",
    }

    r = client.post('/register', json=payload)
    assert r.status_code == 201
    data = r.json()
    assert data['email'] == payload['email']
    assert data['status'] == 'pending'
    assert 'id' in data


def test_register_duplicate_email(client):
    payload = {
        "nama_lengkap": "Ani",
        "email": "ani@example.com",
        "phone": "+628123456780",
        "tanggal_lahir": "2001-02-02",
        "alamat": "Jl. Sudirman",
        "jalur_masuk": "SNBP",
    }
    r1 = client.post('/register', json=payload)
    assert r1.status_code == 201

    r2 = client.post('/register', json=payload)
    assert r2.status_code == 409
    assert 'Email already registered' in r2.json().get('detail', '')


def test_approve_generate_nim(client, db):
    # use db fixture to create program_studi and read created calon
    prog = create_program(db, kode='XYZ')

    payload = {
        "nama_lengkap": "Charlie",
        "email": "charlie@example.com",
        "phone": "+628123456781",
        "tanggal_lahir": "1999-03-03",
        "alamat": "Jl. Mawar",
        "jalur_masuk": "Mandiri",
        "program_studi_id": prog.id,
    }
    r = client.post('/register', json=payload)
    assert r.status_code == 201
    calon_id = r.json()['id']

    r2 = client.put(f'/approve/{calon_id}')
    assert r2.status_code == 200
    nim = r2.json().get('nim')
    assert nim is not None

    year = datetime.now(UTC).year
    assert nim.startswith(f"{year}{prog.kode}-")
    # sequence should be 0001 for first approval
    assert nim.endswith('0001')


def test_approve_idempotent(client, db):
    prog = create_program(db, kode='PRS')

    payload = {
        "nama_lengkap": "Dewi",
        "email": "dewi@example.com",
        "phone": "+628123456782",
        "tanggal_lahir": "2002-04-04",
        "alamat": "Jl. Kenanga",
        "jalur_masuk": "SNBT",
        "program_studi_id": prog.id,
    }
    r = client.post('/register', json=payload)
    assert r.status_code == 201
    calon_id = r.json()['id']

    r1 = client.put(f'/approve/{calon_id}')
    assert r1.status_code == 200
    nim1 = r1.json().get('nim')
    assert nim1 is not None

    # second approval should return 409 and not generate a new NIM
    r2 = client.put(f'/approve/{calon_id}')
    assert r2.status_code == 409
    assert 'already approved' in r2.json().get('detail', '')

    # confirm stored nim remains same
    r3 = client.get(f'/status/{calon_id}')
    assert r3.status_code == 200
    assert r3.json().get('nim') == nim1


def test_invalid_phone_format(client):
    payload = {
        "nama_lengkap": "Eko",
        "email": "eko@example.com",
        "phone": "12345",
        "tanggal_lahir": "2000-05-05",
        "alamat": "Jl. Pinang",
        "jalur_masuk": "SNBP",
    }
    r = client.post('/register', json=payload)
    assert r.status_code == 400
    assert 'Invalid phone format' in r.json().get('detail', '')
