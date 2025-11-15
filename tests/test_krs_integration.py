from hypothesis import given, strategies as st, settings, assume
from django.test import TestCase
from core.models import Mahasiswa, Matakuliah, MatakuliahPrerequisite, JadwalKuliah, KRS, KRSDetail
from core.krs_validators import PrerequisiteValidator, ConflictValidator, DuplicateValidator
from django.contrib.auth import get_user_model
from datetime import time

User = get_user_model()

class KRSIntegrationTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        # Create test user & student
        cls.user = User.objects.create_user(
            username='test_student',
            password='test12345',
            email='test@example.com'
        )
        cls.mahasiswa = Mahasiswa.objects.get(user=cls.user)
        cls.mahasiswa.nim = 'TEST001'
        cls.mahasiswa.save()

        # Create courses with prerequisites
        cls.mk_kalkulus1 = Matakuliah.objects.create(
            kode='MAT101',
            nama='Kalkulus 1',
            sks=3
        )
        cls.mk_kalkulus2 = Matakuliah.objects.create(
            kode='MAT102',
            nama='Kalkulus 2',
            sks=3
        )
        cls.mk_fisika1 = Matakuliah.objects.create(
            kode='FIS101',
            nama='Fisika Dasar 1',
            sks=4
        )
        cls.mk_fisika2 = Matakuliah.objects.create(
            kode='FIS102',
            nama='Fisika Dasar 2',
            sks=4
        )
        
        # Set prerequisites
        MatakuliahPrerequisite.objects.create(
            matakuliah=cls.mk_kalkulus2,
            prasyarat=cls.mk_kalkulus1
        )
        MatakuliahPrerequisite.objects.create(
            matakuliah=cls.mk_fisika2,
            prasyarat=cls.mk_fisika1
        )
        MatakuliahPrerequisite.objects.create(
            matakuliah=cls.mk_fisika2,
            prasyarat=cls.mk_kalkulus1
        )

    def test_prerequisite_validation_with_completed_courses(self):
        """Test prerequisite validation when student has completed prerequisites."""
        # Create approved KRS with passing grade for prerequisites
        krs_prev = KRS.objects.create(
            mahasiswa=self.mahasiswa,
            semester='2023/1',
            status='APPROVED'
        )
        KRSDetail.objects.create(
            krs=krs_prev,
            matakuliah=self.mk_kalkulus1,
            nilai_angka=80.00,
            nilai_huruf='A'
        )
        KRSDetail.objects.create(
            krs=krs_prev,
            matakuliah=self.mk_fisika1,
            nilai_angka=75.00,
            nilai_huruf='B'
        )

        # Try to take courses that require prerequisites
        validator = PrerequisiteValidator()
        result = validator.validate({
            'mahasiswa': self.mahasiswa,
            'selected_courses': [self.mk_kalkulus2, self.mk_fisika2]
        })

        self.assertTrue(result.passed)
        self.assertIsNone(result.message)

    def test_prerequisite_validation_with_missing_prerequisite(self):
        """Test prerequisite validation fails when prerequisites not met."""
        # Create approved KRS with only one prerequisite passed
        krs_prev = KRS.objects.create(
            mahasiswa=self.mahasiswa,
            semester='2023/1',
            status='APPROVED'
        )
        KRSDetail.objects.create(
            krs=krs_prev,
            matakuliah=self.mk_kalkulus1,
            nilai_angka=80.00,
            nilai_huruf='A'
        )

        # Try to take Fisika 2 without completing Fisika 1
        validator = PrerequisiteValidator()
        result = validator.validate({
            'mahasiswa': self.mahasiswa,
            'selected_courses': [self.mk_fisika2]
        })

        self.assertFalse(result.passed)
        self.assertIn('FIS101', result.message)

    def test_prerequisite_validation_with_failed_grade(self):
        """Test prerequisite validation fails with grade below C."""
        # Create approved KRS with failing grade
        krs_prev = KRS.objects.create(
            mahasiswa=self.mahasiswa,
            semester='2023/1',
            status='APPROVED'
        )
        KRSDetail.objects.create(
            krs=krs_prev,
            matakuliah=self.mk_kalkulus1,
            nilai_angka=50.00,
            nilai_huruf='D'
        )

        # Try to take course requiring the failed prerequisite
        validator = PrerequisiteValidator()
        result = validator.validate({
            'mahasiswa': self.mahasiswa,
            'selected_courses': [self.mk_kalkulus2]
        })

        self.assertFalse(result.passed)
        self.assertIn('MAT101', result.message)

    def test_schedule_conflict_validation(self):
        """Test schedule conflict detection."""
        # Create overlapping schedules
        JadwalKuliah.objects.create(
            matakuliah=self.mk_kalkulus2,
            hari='Senin',
            jam_mulai=time(8, 0),
            jam_selesai=time(9, 30),
            ruangan='R101',
            semester='2023/2'
        )
        JadwalKuliah.objects.create(
            matakuliah=self.mk_fisika2,
            hari='Senin',
            jam_mulai=time(9, 0),
            jam_selesai=time(10, 30),
            ruangan='R102',
            semester='2023/2'
        )

        validator = ConflictValidator()
        result = validator.validate({
            'semester': '2023/2',
            'selected_courses': [self.mk_kalkulus2, self.mk_fisika2]
        })

        self.assertFalse(result.passed)
        self.assertIn('bentrok', result.message)

    def test_duplicate_enrollment_validation(self):
        """Test duplicate enrollment detection."""
        # Create previous KRS with passed course
        krs_prev = KRS.objects.create(
            mahasiswa=self.mahasiswa,
            semester='2023/1',
            status='APPROVED'
        )
        KRSDetail.objects.create(
            krs=krs_prev,
            matakuliah=self.mk_kalkulus1,
            nilai_angka=80.00,
            nilai_huruf='A'
        )

        # Try to take the same course again
        validator = DuplicateValidator()
        result = validator.validate({
            'mahasiswa': self.mahasiswa,
            'semester': '2023/2',
            'selected_courses': [self.mk_kalkulus1]
        })

        self.assertFalse(result.passed)
        self.assertIn('sudah pernah diambil', result.message.lower())