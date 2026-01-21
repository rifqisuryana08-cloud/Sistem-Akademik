from django.test import TestCase
from django.contrib.auth import get_user_model

from core.utils.transcript import build_transcript_context


class TranscriptUtilsTests(TestCase):
    def test_build_transcript_context_empty(self):
        User = get_user_model()
        u = User.objects.create_user(username='mhs1', password='pass', role=User.Role.MAHASISWA, first_name='John', last_name='Doe')
        mhs = u.mahasiswa_profile
        mhs.nim = '2025001'
        mhs.prodi = 'Teknik'
        mhs.angkatan = 2025
        mhs.save()

        ctx = build_transcript_context(mhs)
        self.assertIn('student', ctx)
        self.assertEqual(ctx['student'], mhs)
        self.assertIn('semesters', ctx)
        self.assertIsInstance(ctx['semesters'], list)
        self.assertIn('totals', ctx)
        self.assertIn('ipk', ctx['totals'])
