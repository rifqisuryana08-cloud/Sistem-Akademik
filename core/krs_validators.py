from __future__ import annotations
from dataclasses import dataclass
from typing import Optional, List, Any
from abc import ABC, abstractmethod
from django.db.models import Q
from django.utils import timezone
from .models import KRSDetail, JadwalKuliah, Matakuliah


@dataclass
class ValidationResult:
    passed: bool
    message: Optional[str] = None


class Validator(ABC):
    """Abstract base class for KRS validators implementing Chain of Responsibility."""

    def __init__(self) -> None:
        self._next: Optional[Validator] = None

    def set_next(self, next_validator: "Validator") -> "Validator":
        self._next = next_validator
        return next_validator

    def validate(self, context: dict) -> ValidationResult:
        """Run this validator, then the next one if this passes.
        
        context is a dict with:
            - 'mahasiswa': Mahasiswa instance
            - 'selected_courses': List[Matakuliah | dict]
            - 'semester': str (format: 2023/1)
        """
        result = self._handle(context)
        if not result.passed:
            return result
        if self._next:
            return self._next.validate(context)
        return ValidationResult(True)

    @abstractmethod
    def _handle(self, context: dict) -> ValidationResult:
        """Perform validator-specific check. Return ValidationResult."""
        raise NotImplementedError


class SKSValidator(Validator):
    """Validate total SKS in selected courses does not exceed limit (default 24)."""

    def __init__(self, max_sks: int = 24) -> None:
        super().__init__()
        self.max_sks = max_sks

    def _handle(self, context: dict) -> ValidationResult:
        courses = context.get('selected_courses') or []
        total = 0
        for c in courses:
            sks = getattr(c, 'sks', None)
            if sks is None and isinstance(c, dict):
                sks = c.get('sks')
            total += int(sks or 0)
        if total > self.max_sks:
            return ValidationResult(False, f'Total SKS {total} melebihi batas {self.max_sks}')
        return ValidationResult(True)


class PrerequisiteValidator(Validator):
    """Validate student has satisfied prerequisites for selected courses."""

    def _handle(self, context: dict) -> ValidationResult:
        mahasiswa = context.get('mahasiswa')
        if not mahasiswa:
            return ValidationResult(False, "Data mahasiswa tidak ditemukan")
        
        # Get completed courses with grade >= C
        completed = set(
            KRSDetail.objects.filter(
                krs__mahasiswa=mahasiswa,
                nilai_huruf__in=['A', 'B', 'C'],
                krs__status='APPROVED'
            ).values_list('matakuliah__kode', flat=True)
        )
        
        for c in context.get('selected_courses') or []:
            kode = getattr(c, 'kode', None)
            if kode is None and isinstance(c, dict):
                kode = c.get('kode')
            if not kode:
                continue
                
            # Get prerequisites
            try:
                matkul = Matakuliah.objects.get(kode=kode)
            except Matakuliah.DoesNotExist:
                continue
                
            missing = [p for p in matkul.prerequisites if p not in completed]
            if missing:
                return ValidationResult(
                    False,
                    f"Prasyarat belum terpenuhi untuk {kode}: {', '.join(missing)}"
                )
        return ValidationResult(True)


class ConflictValidator(Validator):
    """Validate there is no schedule conflict among selected courses."""

    def _check_overlap(self, jadwal1: JadwalKuliah, jadwal2: JadwalKuliah) -> bool:
        """Check if two schedules overlap."""
        if jadwal1.hari != jadwal2.hari:
            return False
            
        start1 = jadwal1.jam_mulai
        end1 = jadwal1.jam_selesai
        start2 = jadwal2.jam_mulai
        end2 = jadwal2.jam_selesai
        
        return (start1 < end2 and start2 < end1)

    def _handle(self, context: dict) -> ValidationResult:
        semester = context.get('semester')
        if not semester:
            return ValidationResult(False, "Semester tidak ditemukan")
            
        selected = []
        for c in context.get('selected_courses') or []:
            if isinstance(c, dict):
                cid = c.get('id')
                if cid:
                    selected.append(cid)
            else:
                selected.append(c.id)
                
        if not selected:
            return ValidationResult(True)
            
        # Get all schedules for selected courses in this semester
        matkuls = Matakuliah.objects.filter(
            id__in=selected
        ).prefetch_related('jadwal')
        
        # Check each schedule pair for conflicts
        for i, mk1 in enumerate(matkuls):
            jadwal1 = mk1.jadwal.filter(semester=semester)
            for mk2 in list(matkuls)[i+1:]:
                jadwal2 = mk2.jadwal.filter(semester=semester)
                for j1 in jadwal1:
                    for j2 in jadwal2:
                        if self._check_overlap(j1, j2):
                            return ValidationResult(
                                False,
                                f"Jadwal bentrok: {mk1.kode} ({j1.hari} {j1.jam_mulai:%H:%M}) "
                                f"dengan {mk2.kode} ({j2.hari} {j2.jam_mulai:%H:%M})"
                            )
        return ValidationResult(True)


class DuplicateValidator(Validator):
    """Validate no duplicate course enrollments."""

    def _handle(self, context: dict) -> ValidationResult:
        mahasiswa = context.get('mahasiswa')
        semester = context.get('semester')
        selected = context.get('selected_courses') or []
        
        if not mahasiswa or not semester:
            return ValidationResult(False, "Data mahasiswa atau semester tidak lengkap")
            
        # Get selected course codes
        codes = []
        for c in selected:
            if isinstance(c, dict):
                code = c.get('kode')
            else:
                code = c.kode
            if code:
                codes.append(code)
                
        # Check for duplicates in current selection
        if len(codes) != len(set(codes)):
            return ValidationResult(False, "Terdapat mata kuliah yang dipilih lebih dari sekali")
            
        # Check for duplicates with existing approved courses
        enrolled = set(
            KRSDetail.objects.filter(
                Q(krs__mahasiswa=mahasiswa) & 
                ~Q(krs__semester=semester) &  # Exclude current semester
                Q(krs__status='APPROVED') &
                Q(nilai_huruf__in=['A', 'B', 'C', 'D'])  # Only count passed courses
            ).values_list('matakuliah__kode', flat=True)
        )
        
        duplicates = [code for code in codes if code in enrolled]
        if duplicates:
            return ValidationResult(
                False, 
                f"Mata kuliah sudah pernah diambil dan lulus: {', '.join(duplicates)}"
            )
            
        return ValidationResult(True)


def build_default_krs_chain() -> Validator:
    """Create default chain with all KRS validators in order:
    SKSValidator -> PrerequisiteValidator -> ConflictValidator -> DuplicateValidator
    """
    sks = SKSValidator()
    prereq = PrerequisiteValidator()
    conflict = ConflictValidator()
    duplicate = DuplicateValidator()
    
    sks.set_next(prereq).set_next(conflict).set_next(duplicate)
    return sks


__all__ = [
    'ValidationResult',
    'Validator',
    'SKSValidator',
    'PrerequisiteValidator',
    'ConflictValidator',
    'DuplicateValidator',
    'build_default_krs_chain',
]
