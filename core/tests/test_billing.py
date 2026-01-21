from django.test import TestCase
from datetime import date, timedelta
from decimal import Decimal
from core.models import Mahasiswa, User, Billing
from core.services.billing import generate_billing_for_semester


class BillingServiceTest(TestCase):
    def setUp(self):
        # create users without creating implicit Mahasiswa profiles (set role to ADMIN), then make explicit Mahasiswa
        u1 = User.objects.create_user(username='teknik', password='x', role=User.Role.ADMIN)
        u2 = User.objects.create_user(username='ekonomi', password='x', role=User.Role.ADMIN)
        self.m1 = Mahasiswa.objects.create(user=u1, nim='2026001', prodi='Teknik')
        self.m2 = Mahasiswa.objects.create(user=u2, nim='2026002', prodi='Ekonomi')

    def test_generate_billing_creates_expected_bills(self):
        semester = '2026/1'
        start = date(2026, 1, 10)
        created = generate_billing_for_semester(semester, start)
        self.assertEqual(len(created), 2)
        b1 = Billing.objects.get(mahasiswa=self.m1, semester=semester)
        b2 = Billing.objects.get(mahasiswa=self.m2, semester=semester)
        self.assertEqual(b1.amount, Decimal('5000000'))
        self.assertEqual(b2.amount, Decimal('4000000'))
        self.assertEqual(b1.due_date, start + timedelta(days=14))
        self.assertEqual(b1.status, Billing.Status.UNPAID)

    def test_generate_billing_is_idempotent(self):
        semester = '2026/1'
        start = date(2026, 1, 10)
        generate_billing_for_semester(semester, start)
        generate_billing_for_semester(semester, start)
        self.assertEqual(Billing.objects.filter(semester=semester).count(), 2)
