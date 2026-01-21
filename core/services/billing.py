from datetime import date, timedelta
from decimal import Decimal
from django.db import transaction
from typing import Iterable, List

from core.models import Mahasiswa, Billing

# Amount mapping (in local currency, e.g., IDR)
PRODI_AMOUNTS = {
    'teknik': Decimal('5000000'),
    'ekonomi': Decimal('4000000'),
}


def amount_for_prodi(prodi: str) -> Decimal:
    """Determine amount based on `prodi` string."""
    if not prodi:
        return PRODI_AMOUNTS.get('ekonomi')
    p = prodi.lower()
    if 'teknik' in p:
        return PRODI_AMOUNTS['teknik']
    if 'ekonomi' in p:
        return PRODI_AMOUNTS['ekonomi']
    # default
    return PRODI_AMOUNTS.get('ekonomi')


def generate_billing_for_semester(semester: str, semester_start_date: date, mahasiswa_qs: Iterable[Mahasiswa] | None = None) -> List[Billing]:
    """Generate billing records for all mahasiswa (or given queryset) for a semester.

    - Creates one Billing per mahasiswa per semester if not exists
    - Amount determined by `prodi` (Teknik: 5,000,000; Ekonomi: 4,000,000)
    - Due date is 14 days after `semester_start_date`
    - Initial status: UNPAID

    Returns list of created Billing objects.
    """
    if mahasiswa_qs is None:
        mahasiswa_qs = Mahasiswa.objects.all()

    created: List[Billing] = []
    due_date = semester_start_date + timedelta(days=14)

    with transaction.atomic():
        for m in mahasiswa_qs:
            if Billing.objects.filter(mahasiswa=m, semester=semester).exists():
                continue
            amount = amount_for_prodi(m.prodi)
            b = Billing.objects.create(
                mahasiswa=m,
                semester=semester,
                amount=amount,
                due_date=due_date,
                status=Billing.Status.UNPAID,
            )
            created.append(b)

    return created
