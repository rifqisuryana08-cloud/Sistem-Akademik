from datetime import date, datetime
from typing import Optional, Annotated
from pydantic import BaseModel, EmailStr, Field, field_validator


class CalonCreate(BaseModel):
    nama_lengkap: Annotated[str, Field(min_length=1)]
    email: EmailStr
    # Biarkan endpoint yang melakukan validasi format/length untuk mengembalikan 400
    phone: str
    tanggal_lahir: Optional[date] = None
    alamat: Optional[str] = None
    program_studi_id: Optional[int] = None
    jalur_masuk: str

    @field_validator('nama_lengkap', 'phone', 'jalur_masuk')
    @classmethod
    def strip_whitespace(cls, v: str) -> str:
        return v.strip() if v else v


class CalonResponse(BaseModel):
    id: int
    nama_lengkap: str
    email: EmailStr
    phone: str
    tanggal_lahir: Optional[date] = None
    alamat: Optional[str] = None
    program_studi_id: Optional[int] = None
    jalur_masuk: str
    status: str
    created_at: datetime
    approved_at: Optional[datetime] = None
    nim: Optional[str] = None

    model_config = {
        'from_attributes': True
    }
