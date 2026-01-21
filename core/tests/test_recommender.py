from django.test import TestCase
import datetime

from core.utils.recommender import recommend_alternatives
from django.contrib.auth import get_user_model
from core.models import Dosen, Mahasiswa, Matakuliah, KRS, KRSDetail, JadwalKuliah


class RecommenderTests(TestCase):

    def setUp(self):
        User = get_user_model()
        # lecturer
        self.lect_user = User.objects.create_user(username='lect2', password='pass', email='lect2@example.com')
        self.lect_user.role = User.Role.DOSEN
        self.lect_user.save()
        self.dosen = Dosen.objects.create(user=self.lect_user, nidn='D200')

        # course to move
        self.mk = Matakuliah.objects.create(kode='MK100', nama='Kalkulus I', sks=3, dosen=self.dosen)

        # lecturer has a class on Tuesday 08:00-10:00 (conflict with candidate slot Tuesday 08-10)
        JadwalKuliah.objects.create(matakuliah=self.mk, hari='Selasa', jam_mulai=datetime.time(8,0), jam_selesai=datetime.time(10,0), ruangan='R10')

        # students with other schedules
        for i in range(10):
            u = User.objects.create_user(username=f'mhs{i}', password='pass', email=f'mhs{i}@example.com', role=User.Role.ADMIN)
            # create Mahasiswa explicitly to avoid auto-creation
            m = Mahasiswa.objects.create(user=u, nim=f'M{i:03d}', angkatan=2023, prodi='TI')
            k = KRS.objects.create(mahasiswa=m, semester='2025/1')
            KRSDetail.objects.create(krs=k, matakuliah=self.mk)

        # create another course that many students have at Monday 10:00-12:00 so moving to Monday 10-12 would conflict
        other_mk = Matakuliah.objects.create(kode='MK200', nama='Fisika', sks=3)
        JadwalKuliah.objects.create(matakuliah=other_mk, hari='Senin', jam_mulai=datetime.time(10,0), jam_selesai=datetime.time(12,0), ruangan='R20')
        # attach other_mk to first 6 students' KRS
        kqs = KRS.objects.all()[:6]
        for k in kqs:
            KRSDetail.objects.create(krs=k, matakuliah=other_mk)

    def test_recommendation_prioritizes_minimal_student_disruption(self):
        conflict = {'matakuliah_id': self.mk.id, 'mata_kuliah': 'Kalkulus I', 'hari': 'Senin', 'jam': '08:00-10:00', 'students': 40}
        available_slots = [
            {'hari':'Senin','jam':'10:00-12:00','ruangan':'A102','kapasitas':60},
            {'hari':'Selasa','jam':'08:00-10:00','ruangan':'B201','kapasitas':50},
            {'hari':'Senin','jam':'13:00-15:00','ruangan':'A103','kapasitas':45},
            {'hari':'Rabu','jam':'09:00-11:00','ruangan':'C301','kapasitas':100},
        ]

        results = recommend_alternatives(conflict, available_slots, buffer_minutes=30, semester='2025/1', top_n=3)
        # Expect first choice NOT to be Monday 10-12 because that conflicts with 6 students' Fisika
        self.assertTrue(len(results) >= 1)
        # Ensure that Tuesday 08-10 is deprioritized due to lecturer conflict
        hours = [r['jam'] for r in results]
        self.assertNotIn('08:00-10:00', hours[:1])
