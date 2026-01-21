from django.test import TestCase, Client
from django.contrib.auth import get_user_model
import datetime
from core.models import Dosen, Matakuliah, JadwalKuliah


class ScheduleAdminViewTests(TestCase):

    def setUp(self):
        User = get_user_model()
        self.client = Client()
        self.staff = User.objects.create_user(username='admin2', password='pass', email='a@example.com')
        self.staff.is_staff = True
        self.staff.is_superuser = True
        self.staff.save()
        self.client.login(username='admin2', password='pass')

        self.lect_user = User.objects.create_user(username='lect3', password='pass', email='lect3@example.com', role=User.Role.DOSEN)
        self.dosen = Dosen.objects.create(user=self.lect_user, nidn='D300')
        self.mk = Matakuliah.objects.create(kode='MK300', nama='Statistika', sks=3, dosen=self.dosen)
        self.j = JadwalKuliah.objects.create(matakuliah=self.mk, hari='Senin', jam_mulai=datetime.time(8,0), jam_selesai=datetime.time(10,0), ruangan='R1')

    def test_get_view_returns_form(self):
        res = self.client.get('/jadwal/recommend/?jadwal=%d' % self.j.pk)
        self.assertEqual(res.status_code, 200)
        self.assertIn('Payload JSON', res.content.decode())

    def test_post_returns_recommendations(self):
        payload = {
            'conflict': {'matakuliah_id': self.mk.id, 'hari': 'Senin', 'jam': '08:00-10:00', 'students': 40},
            'available_slots': [{'hari':'Senin','jam':'10:00-12:00','ruangan':'A102','kapasitas':60}],
            'buffer_minutes': 30
        }
        res = self.client.post('/jadwal/recommend/', data=payload, content_type='application/json')
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertIn('results', data)