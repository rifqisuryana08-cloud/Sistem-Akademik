from typing import List, Optional
from django.db import transaction
from django.core.exceptions import ValidationError
from .models import KRS, KRSDetail, Mahasiswa, Matakuliah
from .krs_validators import build_default_krs_chain


class KRSManager:
    """Service class to manage KRS operations."""

    def __init__(self):
        self.validator_chain = build_default_krs_chain()

    def get_active_krs(self, mahasiswa: Mahasiswa, semester: str) -> Optional[KRS]:
        """Get active KRS for student in given semester."""
        try:
            return KRS.objects.get(
                mahasiswa=mahasiswa,
                semester=semester,
                status__in=[KRS.Status.DRAFT, KRS.Status.REVISION]
            )
        except KRS.DoesNotExist:
            return None

    @transaction.atomic
    def add_course(self, nim: str, kode_mk: str, semester: str) -> KRSDetail:
        """Add a course to student's KRS.
        
        Args:
            nim: Student NIM
            kode_mk: Course code
            semester: Academic semester (format: 2023/1)
            
        Returns:
            The created KRSDetail instance
            
        Raises:
            ValidationError: If validation fails
            Mahasiswa.DoesNotExist: If student not found
            Matakuliah.DoesNotExist: If course not found
        """
        # Get student and course
        mahasiswa = Mahasiswa.objects.get(nim=nim)
        matakuliah = Matakuliah.objects.get(kode=kode_mk)
        
        # Get or create KRS
        krs, created = KRS.objects.get_or_create(
            mahasiswa=mahasiswa,
            semester=semester,
            defaults={'status': KRS.Status.DRAFT}
        )
        
        if not created and krs.status not in [KRS.Status.DRAFT, KRS.Status.REVISION]:
            raise ValidationError(
                f"KRS sudah {krs.get_status_display()}, tidak bisa menambah mata kuliah"
            )
            
        # Validate with current selection + new course
        current_courses = list(krs.matakuliah.all())
        current_courses.append(matakuliah)
        
        result = self.validator_chain.validate({
            'mahasiswa': mahasiswa,
            'semester': semester,
            'selected_courses': current_courses
        })
        
        if not result.passed:
            raise ValidationError(result.message)
            
        # Create KRS detail
        detail, created = KRSDetail.objects.get_or_create(
            krs=krs,
            matakuliah=matakuliah
        )
        return detail

    @transaction.atomic
    def remove_course(self, nim: str, kode_mk: str, semester: str):
        """Remove a course from student's KRS.
        
        Args:
            nim: Student NIM
            kode_mk: Course code
            semester: Academic semester
            
        Raises:
            ValidationError: If KRS not in draft/revision
            KRS.DoesNotExist: If KRS not found
            KRSDetail.DoesNotExist: If course not in KRS
        """
        krs = KRS.objects.get(
            mahasiswa__nim=nim,
            semester=semester
        )
        
        if krs.status not in [KRS.Status.DRAFT, KRS.Status.REVISION]:
            raise ValidationError(
                f"KRS sudah {krs.get_status_display()}, tidak bisa menghapus mata kuliah"
            )
            
        detail = KRSDetail.objects.get(
            krs=krs,
            matakuliah__kode=kode_mk
        )
        detail.delete()

    def validate_krs(self, nim: str, semester: str) -> bool:
        """Validate all rules for a student's KRS.
        
        Args:
            nim: Student NIM
            semester: Academic semester
            
        Returns:
            True if valid, raises ValidationError otherwise
            
        Raises:
            ValidationError: With specific validation error
            KRS.DoesNotExist: If KRS not found
        """
        krs = KRS.objects.get(
            mahasiswa__nim=nim,
            semester=semester
        )
        
        result = self.validator_chain.validate({
            'mahasiswa': krs.mahasiswa,
            'semester': semester,
            'selected_courses': krs.matakuliah.all()
        })
        
        if not result.passed:
            raise ValidationError(result.message)
        return True

    @transaction.atomic
    def submit_krs(self, nim: str, semester: str):
        """Submit KRS for approval.
        
        Args:
            nim: Student NIM
            semester: Academic semester
            
        Raises:
            ValidationError: If validation fails
            KRS.DoesNotExist: If KRS not found
        """
        krs = KRS.objects.get(
            mahasiswa__nim=nim,
            semester=semester
        )
        
        # Validate first
        self.validate_krs(nim, semester)
        
        # Only allow submit from draft/revision
        if krs.status not in [KRS.Status.DRAFT, KRS.Status.REVISION]:
            raise ValidationError(
                f"KRS tidak bisa disubmit karena status {krs.get_status_display()}"
            )

        krs.status = KRS.Status.SUBMITTED
        krs.save()

    @transaction.atomic
    def approve_krs(self, nim: str, semester: str, dosen_id: int):
        """Approve a submitted KRS.
        
        Args:
            nim: Student NIM
            semester: Academic semester
            dosen_id: Approving lecturer ID
            
        Raises:
            ValidationError: If status transition invalid
            KRS.DoesNotExist: If KRS not found
        """
        krs = KRS.objects.get(
            mahasiswa__nim=nim,
            semester=semester
        )
        
        # Verify dosen is student's PA
        if krs.mahasiswa.dosen_pa_id != dosen_id:
            raise ValidationError("Hanya dosen PA yang dapat menyetujui KRS")
        
        # Only allow approve from submitted status
        if krs.status != KRS.Status.SUBMITTED:
            raise ValidationError(
                f"KRS tidak bisa diapprove karena status {krs.get_status_display()}"
            )
            
        krs.status = KRS.Status.APPROVED 
        krs.save()