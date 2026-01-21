from django.test import TestCase
from datetime import date, timedelta
from decimal import Decimal
from django.utils import timezone
from core.services.reports import generate_payment_insights_from_csv
from core.models import User, Mahasiswa, Billing, Payment


class ReportsTest(TestCase):
    def setUp(self):
        u1 = User.objects.create_user(username='a', password='x', role=User.Role.ADMIN)
        u2 = User.objects.create_user(username='b', password='x', role=User.Role.ADMIN)
        u3 = User.objects.create_user(username='c', password='x', role=User.Role.ADMIN)
        self.m1 = Mahasiswa.objects.create(user=u1, nim='2028001', prodi='Teknik')
        self.m2 = Mahasiswa.objects.create(user=u2, nim='2028002', prodi='Ekonomi')
        self.m3 = Mahasiswa.objects.create(user=u3, nim='2028003', prodi='Teknik')

        today = timezone.now().date()
        two_months_ago = today - timedelta(days=70)

        # Create billings
        self.b1 = Billing.objects.create(mahasiswa=self.m1, semester='2028/1', amount=Decimal('5000000'), due_date=two_months_ago, status=Billing.Status.UNPAID)
        self.b2 = Billing.objects.create(mahasiswa=self.m2, semester='2028/1', amount=Decimal('4000000'), due_date=today, status=Billing.Status.UNPAID)
        self.b3 = Billing.objects.create(mahasiswa=self.m3, semester='2028/1', amount=Decimal('5000000'), due_date=today, status=Billing.Status.PAID)

        # Create a full payment for m3 in current month
        Payment.objects.create(billing=self.b3, amount=Decimal('5000000'), method='bank', transaction_id='t_ok', status=Payment.Status.SUCCESS)

    def test_generate_payment_insights(self):
        today = timezone.now().date()
        csv = (
            'nim,jumlah,tanggal,status\n'
            f'{self.m1.nim},0,{today.isoformat()},failed\n'
            f'{self.m2.nim},4000000,{today.isoformat()},success\n'
            f'{self.m3.nim},5000000,{today.isoformat()},success\n'
        )

        res = generate_payment_insights_from_csv(csv)

        # revenue this month should count successful payments in csv: m2 + m3
        self.assertEqual(res['total_revenue_month'], 9000000.0)
        self.assertEqual(res['students_considered'], 3)
        self.assertEqual(res['paid_students_this_month'], 2)
        self.assertAlmostEqual(res['collection_rate_percent'], round(2/3*100, 2))

        # top debtors should include m1 (outstanding=5,000,000) and m2 (outstanding=4,000,000)
        top = res['top_debtors']
        self.assertTrue(any(d['nim'] == self.m1.nim and d['outstanding'] == 5000000.0 for d in top))
        self.assertTrue(any(d['nim'] == self.m2.nim and d['outstanding'] == 4000000.0 for d in top))

        # reminders: b1 is older than 2 months
        self.assertEqual(res['reminders_count'], 1)
        self.assertIn('Kirim reminder ke 1 mahasiswa', res['recommended_action'])
