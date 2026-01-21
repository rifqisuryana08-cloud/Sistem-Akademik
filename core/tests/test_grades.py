from django.test import TestCase

from django.contrib.auth import get_user_model
from core.models import Mahasiswa, Matakuliah, KRS, KRSDetail
from core.utils.grades import calculate_ipk


class GradesTests(TestCase):

    def setUp(self):
        User = get_user_model()
        # create user and mahasiswa
        u = User.objects.create_user(username='mhs_ipk', password='pass', email='ipk@example.com', role=User.Role.ADMIN)
        self.mhs = Mahasiswa.objects.create(user=u, nim='IPK001', angkatan=2025, prodi='TI')

    def test_perfect_scores_all_A(self):
        # create 3 courses with SKS 3, 4, 2
        mk1 = Matakuliah.objects.create(kode='MK1', nama='MK1', sks=3)
        mk2 = Matakuliah.objects.create(kode='MK2', nama='MK2', sks=4)
        mk3 = Matakuliah.objects.create(kode='MK3', nama='MK3', sks=2)

        k = KRS.objects.create(mahasiswa=self.mhs, semester='2025/1')
        KRSDetail.objects.create(krs=k, matakuliah=mk1, nilai_huruf='A')
        KRSDetail.objects.create(krs=k, matakuliah=mk2, nilai_huruf='A')
        KRSDetail.objects.create(krs=k, matakuliah=mk3, nilai_huruf='A')

        ipk = calculate_ipk(self.mhs)
        self.assertEqual(ipk, 4.0)

    def test_repeated_course_take_highest_grade(self):
        mk = Matakuliah.objects.create(kode='MKX', nama='MKX', sks=3)
        mk2 = Matakuliah.objects.create(kode='MKY', nama='MKY', sks=3)

        k1 = KRS.objects.create(mahasiswa=self.mhs, semester='2025/1')
        KRSDetail.objects.create(krs=k1, matakuliah=mk, nilai_huruf='D')
        KRSDetail.objects.create(krs=k1, matakuliah=mk2, nilai_huruf='B')

        # retake mk with higher grade
        k2 = KRS.objects.create(mahasiswa=self.mhs, semester='2025/2')
        KRSDetail.objects.create(krs=k2, matakuliah=mk, nilai_huruf='B')

        ipk = calculate_ipk(self.mhs)
        # expected: mk best B (3.0, sks 3), mk2 B (3.0, sks3) -> average 3.0
        self.assertEqual(ipk, 3.0)

    def test_semester_beginner_no_grades_returns_zero(self):
        # no KRSDetail with grades
        ipk = calculate_ipk(self.mhs)
        self.assertEqual(ipk, 0.0)
