from django.test import TestCase
from hypothesis import given, strategies as st, settings
from core.models import Mahasiswa, Matakuliah, JadwalKuliah, User
from core.krs_validators import SKSValidator, ConflictValidator
from datetime import time


class KRSHypothesisTest(TestCase):
    """Property-based tests for KRS validation logic."""

    @classmethod
    def setUpTestData(cls):
        user = User.objects.create_user(
            username='test_student',
            password='test12345'
        )
        cls.mahasiswa = Mahasiswa.objects.get(user=user)
        cls.mahasiswa.nim = 'TEST001'
        cls.mahasiswa.save()

    def make_test_course(self, sks, kode=None):
        return Matakuliah.objects.create(
            kode=kode or f'MK{sks}',
            nama=f'Test Course {sks} SKS',
            sks=sks
        )

    @settings(max_examples=1000)
    @given(st.lists(st.integers(min_value=1, max_value=4), min_size=0, max_size=10))
    def test_total_sks_never_exceeds_limit(self, sks_list):
        """Property: SKSValidator should pass iff total SKS <= max_sks (24)."""
        courses = [self.make_test_course(sks) for sks in sks_list]
        validator = SKSValidator(max_sks=24)
        
        result = validator.validate({
            'selected_courses': courses,
            'mahasiswa': self.mahasiswa
        })
        
        total = sum(sks_list)
        self.assertEqual(
            result.passed,
            total <= 24,
            f"Validation {'failed' if result.passed else 'passed'} "
            f"unexpectedly for total SKS {total}"
        )

        if not result.passed:
            self.assertIn(str(total), result.message)
            self.assertIn('24', result.message)

    @given(
        st.lists(
            st.tuples(
                st.sampled_from(['Senin', 'Selasa', 'Rabu', 'Kamis', 'Jumat']),
                st.integers(min_value=7, max_value=16),  # jam mulai
                st.integers(min_value=1, max_value=3)    # durasi
            ),
            min_size=2,
            max_size=5
        )
    )
    def test_schedule_conflicts_always_detected(self, schedules):
        """Property: ConflictValidator should detect any overlapping schedules."""
        # Create test courses with the generated schedules
        courses = []
        for i, (hari, start_hour, duration) in enumerate(schedules):
            course = self.make_test_course(3, f'MK{i+1}')
            courses.append(course)
            
            # Create schedule
            JadwalKuliah.objects.create(
                matakuliah=course,
                hari=hari,
                jam_mulai=time(start_hour, 0),
                jam_selesai=time(start_hour + duration, 0),
                ruangan=f'R10{i}',
                semester='2023/2'
            )

        validator = ConflictValidator()
        result = validator.validate({
            'semester': '2023/2',
            'selected_courses': courses
        })

        # Check if there are any overlapping schedules
        has_conflict = False
        for i, (hari1, start1, dur1) in enumerate(schedules):
            for hari2, start2, dur2 in schedules[i+1:]:
                if hari1 == hari2:
                    # Check for overlap
                    if (start1 <= start2 + dur2) and (start2 <= start1 + dur1):
                        has_conflict = True
                        break
            if has_conflict:
                break

        self.assertEqual(
            not result.passed,
            has_conflict,
            f"Conflict detection {'failed' if result.passed == has_conflict else 'passed'} "
            f"for schedules: {schedules}"
        )

        if not result.passed:
            self.assertIn('bentrok', result.message.lower())