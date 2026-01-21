from django.test import TestCase, Client, override_settings
from decimal import Decimal
from core.models import User, Mahasiswa, Billing, Payment
from core.services.payment import process_payment, _compute_signature

class PaymentWorkflowTest(TestCase):
    def setUp(self):
        u = User.objects.create_user(username='u1', password='x', role=User.Role.ADMIN)
        self.m = Mahasiswa.objects.create(user=u, nim='2027001', prodi='Teknik')
        self.billing = Billing.objects.create(mahasiswa=self.m, semester='2027/1', amount=Decimal('5000000'), due_date='2027-01-15')

    def test_process_payment_partial_and_full(self):
        # Partial payment
        p1 = process_payment(self.billing.pk, Decimal('2000000'), 'bank', transaction_id='t1')
        self.billing.refresh_from_db()
        self.assertEqual(p1.amount, Decimal('2000000'))
        self.assertEqual(p1.status, Payment.Status.SUCCESS)
        self.assertEqual(self.billing.status, Billing.Status.PARTIAL)

        # Another payment to complete
        p2 = process_payment(self.billing.pk, Decimal('3000000'), 'bank', transaction_id='t2')
        self.billing.refresh_from_db()
        self.assertEqual(self.billing.status, Billing.Status.PAID)

    @override_settings(PAYMENT_WEBHOOK_SECRET='sekrit')
    def test_handle_webhook_success_and_invalid_signature(self):
        client = Client()
        payload = {
            'transaction_id': 'webtxn1',
            'billing_id': self.billing.pk,
            'amount': '5000000',
            'status': 'success',
            'method': 'gateway',
        }
        sig = _compute_signature(payload, 'sekrit')
        payload['signature'] = sig

        resp = client.post('/payments/webhook/', data=payload, content_type='application/json')
        self.assertEqual(resp.status_code, 200)
        p = Payment.objects.filter(transaction_id='webtxn1').first()
        self.assertIsNotNone(p)
        self.billing.refresh_from_db()
        self.assertEqual(self.billing.status, Billing.Status.PAID)

        # invalid signature
        payload2 = dict(payload)
        payload2['transaction_id'] = 'badtxn'
        payload2['signature'] = 'bad'
        resp2 = client.post('/payments/webhook/', data=payload2, content_type='application/json')
        self.assertEqual(resp2.status_code, 403)
        self.assertIsNone(Payment.objects.filter(transaction_id='badtxn').first())
