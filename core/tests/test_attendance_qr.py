from django.test import TestCase, Client
from django.conf import settings
from core.services.attendance import generate_attendance_qr
import jwt
from django.utils import timezone
from datetime import datetime
from core.models import User

class AttendanceQRTest(TestCase):
    def setUp(self):
        # create staff user to access endpoint
        self.staff = User.objects.create_user(username='staff', password='x', is_staff=True, role=User.Role.ADMIN)
        self.client = Client()
        self.client.login(username='staff', password='x')

    def test_generate_attendance_qr_token_payload(self):
        img, token = generate_attendance_qr(42, valid_minutes=5)
        secret = getattr(settings, 'ATTENDANCE_SECRET', settings.SECRET_KEY)
        decoded = jwt.decode(token, secret, algorithms=['HS256'])
        self.assertEqual(decoded.get('schedule_id'), 42)
        self.assertIn('iat', decoded)
        self.assertIn('exp', decoded)
        self.assertTrue(decoded['exp'] > decoded['iat'])

    def test_attendance_qr_endpoint_returns_png(self):
        resp = self.client.get('/attendance/qr/42/')
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp['Content-Type'], 'image/png')
        self.assertTrue(len(resp.content) > 0)
