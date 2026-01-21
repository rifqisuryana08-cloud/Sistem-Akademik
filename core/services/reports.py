import csv
from io import StringIO
from decimal import Decimal
from datetime import date, timedelta
from typing import Dict, Any, List
from django.utils import timezone
from django.db.models import Sum, F
from core.models import Mahasiswa, Billing, Payment


def _parse_date(value: str):
    if not value:
        return None
    for fmt in ('%Y-%m-%d', '%d/%m/%Y', '%Y/%m/%d'):
        try:
            from datetime import datetime
            return datetime.strptime(value, fmt).date()
        except Exception:
            continue
    # fallback try ISO
    try:
        return date.fromisoformat(value)
    except Exception:
        return None


def _format_currency(amount: Decimal) -> str:
    # simple Indonesian Rupiah formatting without decimals
    a = int(amount)
    return f"Rp {a:,}".replace(',', '.')


def generate_payment_insights_from_csv(csv_content: str) -> Dict[str, Any]:
    """Analyze payment CSV and return JSON-friendly dict with insights.

    CSV columns expected: nim, jumlah, tanggal, status
    """
    f = StringIO(csv_content)
    reader = csv.DictReader(f)

    # Normalize rows
    rows = []
    for r in reader:
        nim = (r.get('nim') or r.get('NIM') or '').strip()
        jumlah_raw = (r.get('jumlah') or r.get('jumlah') or r.get('amount') or '0').strip()
        tanggal_raw = (r.get('tanggal') or r.get('tanggal') or r.get('date') or '').strip()
        status = (r.get('status') or '').strip().lower()
        try:
            jumlah = Decimal(jumlah_raw)
        except Exception:
            jumlah = Decimal('0')
        tanggal = _parse_date(tanggal_raw)

        rows.append({'nim': nim, 'jumlah': jumlah, 'tanggal': tanggal, 'status': status})

    now = timezone.now().date()
    month = now.month
    year = now.year

    total_revenue_month = Decimal('0')
    unique_nims = set()
    paid_nims_this_month = set()

    for r in rows:
        if r['nim']:
            unique_nims.add(r['nim'])
        if r['status'] in ('success', 'paid', 'completed') and r['tanggal'] and r['tanggal'].month == month and r['tanggal'].year == year:
            total_revenue_month += r['jumlah']
            if r['nim']:
                paid_nims_this_month.add(r['nim'])

    collection_rate = (len(paid_nims_this_month) / len(unique_nims) * 100) if unique_nims else 0.0

    # Top 10 outstanding debtors from DB (use current unpaid/partial billings)
    debtors_qs = Billing.objects.filter(status__in=[Billing.Status.UNPAID, Billing.Status.PARTIAL])

    # annotate outstanding: amount - sum(success payments)
    # Use subquery: aggregate per billing
    debtors = []
    for b in debtors_qs.select_related('mahasiswa'):
        paid = b.payments.filter(status=Payment.Status.SUCCESS).aggregate(s=Sum('amount'))['s'] or Decimal('0')
        outstanding = b.amount - paid
        if outstanding <= 0:
            continue
        debtors.append({
            'nim': b.mahasiswa.nim,
            'nama': b.mahasiswa.user.get_full_name() or b.mahasiswa.user.username,
            'billing_semester': b.semester,
            'amount': float(b.amount),
            'outstanding': float(outstanding),
            'due_date': b.due_date.isoformat() if b.due_date else None,
        })

    debtors_sorted = sorted(debtors, key=lambda x: x['outstanding'], reverse=True)[:10]

    # Count reminders: bills with due_date older than 2 months and still unpaid/partial
    cutoff = now - timedelta(days=60)
    reminders_count = Billing.objects.filter(due_date__lt=cutoff, status__in=[Billing.Status.UNPAID, Billing.Status.PARTIAL]).count()

    recommended_action = f"Kirim reminder ke {reminders_count} mahasiswa dengan tunggakan >2 bulan"

    result = {
        'total_revenue_month': float(total_revenue_month),
        'total_revenue_month_formatted': _format_currency(total_revenue_month),
        'collection_rate_percent': round(collection_rate, 2),
        'students_considered': len(unique_nims),
        'paid_students_this_month': len(paid_nims_this_month),
        'top_debtors': debtors_sorted,
        'reminders_count': reminders_count,
        'recommended_action': recommended_action,
    }

    return result
