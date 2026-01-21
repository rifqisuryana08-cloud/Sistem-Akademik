from django.test import TestCase, Client, override_settings
from django.utils import timezone
from datetime import datetime, time, timedelta
import jwt
from core.models import User, Mahasiswa, JadwalKuliah, Matakuliah, KRS, KRSDetail, Attendance
from core.services.attendance import generate_attendance_qr

class AttendanceScanTest(TestCase):
    def setUp(self):
        self.client = Client()
        u = User.objects.create_user(username='a', password='x', role=User.Role.ADMIN)
        self.m = Mahasiswa.objects.create(user=u, nim='2029001', prodi='Teknik')
        self.mat = Matakuliah.objects.create(kode='MK1', nama='MK1')
        # Schedule for today
        today = timezone.now().date()
        days = ['Senin','Selasa','Rabu','Kamis','Jumat','Sabtu','Minggu']
        self.jadwal = JadwalKuliah.objects.create(matakuliah=self.mat, hari=days[timezone.now().weekday()], jam_mulai=(timezone.now() - timedelta(minutes=5)).time(), jam_selesai=(timezone.now() + timedelta(hours=1)).time(), ruangan='A', semester='2029/1')
        # Enroll student
        krs = KRS.objects.create(mahasiswa=self.m, semester='2029/1')
        KRSDetail.objects.create(krs=krs, matakuliah=self.mat)

    def _post_scan(self, minutes_offset=0, valid_minutes=15):
        # generate QR token with valid window
        img, token = generate_attendance_qr(self.jadwal.pk, valid_minutes=valid_minutes)
        return self.client.post('/attendance/scan/', data={'token': token, 'nim': self.m.nim}, content_type='application/json')

    def test_success_hadir(self):
        resp = self._post_scan()
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.json().get('status'), 'hadir')
        self.assertTrue(Attendance.objects.filter(mahasiswa=self.m, jadwal=self.jadwal).exists())

    def test_duplicate_scan(self):
        resp1 = self._post_scan()
        self.assertEqual(resp1.status_code, 200)
        resp2 = self._post_scan()
        self.assertEqual(resp2.status_code, 400)
        self.assertIn('already', resp2.json().get('message'))

    def test_not_enrolled(self):
        # create a new student not enrolled
        u2 = User.objects.create_user(username='b', password='x', role=User.Role.ADMIN)
        m2 = Mahasiswa.objects.create(user=u2, nim='2029002', prodi='Teknik')
        img, token = generate_attendance_qr(self.jadwal.pk)
        resp = self.client.post('/attendance/scan/', data={'token': token, 'nim': m2.nim}, content_type='application/json')
        self.assertEqual(resp.status_code, 400)
        self.assertIn('enrolled', resp.json().get('message'))

    def test_too_late(self):
        # make schedule start 40 minutes earlier so scan is too late
        self.jadwal.jam_mulai = (timezone.now() - timedelta(minutes=40)).time()
        self.jadwal.save()
        img, token = generate_attendance_qr(self.jadwal.pk)
        resp = self.client.post('/attendance/scan/', data={'token': token, 'nim': self.m.nim}, content_type='application/json')
        self.assertEqual(resp.status_code, 400)
        self.assertIn('expired', resp.json().get('message'))

    def test_invalid_token(self):
        resp = self.client.post('/attendance/scan/', data={'token': 'bad', 'nim': self.m.nim}, content_type='application/json')
        self.assertEqual(resp.status_code, 400)
        self.assertIn('Invalid token', resp.json().get('message'))
