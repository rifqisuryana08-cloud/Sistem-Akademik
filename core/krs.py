"""KRS manager utility functions."""
from django.core.exceptions import ValidationError
from .models import Mahasiswa, Matakuliah, KRS, KRSDetail
from django.db import transaction


def add_course(krs: KRS, matakuliah: Matakuliah) -> KRSDetail:
    """Add a course to KRS."""
    if krs.status not in [KRS.Status.DRAFT, KRS.Status.REVISION]:
        raise ValidationError(
            f"Tidak dapat menambah matakuliah ke KRS berstatus {krs.status}"
        )

    krs.clean()  # Run validation
    detail, created = KRSDetail.objects.get_or_create(
        krs=krs,
        matakuliah=matakuliah
    )
    return detail


def remove_course(krs: KRS, matakuliah: Matakuliah):
    """Remove a course from KRS."""
    if krs.status not in [KRS.Status.DRAFT, KRS.Status.REVISION]:
        raise ValidationError(
            f"Tidak dapat menghapus matakuliah dari KRS berstatus {krs.status}"
        )

    KRSDetail.objects.filter(
        krs=krs,
        matakuliah=matakuliah
    ).delete()


@transaction.atomic
def create_krs(mahasiswa: Mahasiswa, semester: str) -> KRS:
    """Create new KRS for student."""
    if KRS.objects.filter(mahasiswa=mahasiswa, semester=semester).exists():
        raise ValidationError(
            f"KRS untuk semester {semester} sudah ada"
        )

    return KRS.objects.create(
        mahasiswa=mahasiswa,
        semester=semester,
        status=KRS.Status.DRAFT
    )