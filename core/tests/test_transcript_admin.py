from django.test import TestCase, RequestFactory
from django.contrib.auth import get_user_model
from django.contrib import admin
from unittest.mock import patch

from core.admin import MahasiswaAdmin
from core.models import Mahasiswa


class TranscriptAdminActionTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.superuser = User.objects.create_superuser(username='admin', password='pw', email='a@b.c')
        # Create a regular user (non-auto Mahasiswa) and create Mahasiswa explicitly to avoid
        # auto-created Mahasiswa with empty 'nim' colliding in tests.
        u = User.objects.create_user(username='mhs1', password='pass', role=User.Role.ADMIN, first_name='John', last_name='Doe')
        from core.models import Mahasiswa
        self.mhs = Mahasiswa.objects.create(user=u, nim='2025001', prodi='Teknik', angkatan=2025)

        self.factory = RequestFactory()
        self.admin = MahasiswaAdmin(Mahasiswa, admin.site)

    @patch('core.admin.generate_transcript_pdf')
    def test_generate_single_pdf_action(self, mock_generate):
        mock_generate.return_value = b'%PDF-1.4\n%EOF'
        request = self.factory.post('/admin/core/mahasiswa/')
        request.user = self.superuser
        qs = Mahasiswa.objects.filter(pk=self.mhs.pk)
        resp = self.admin.generate_transcript_pdf(request, qs)
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp['Content-Type'], 'application/pdf')
        self.assertIn(f'transcript_{self.mhs.nim}.pdf', resp['Content-Disposition'])

    @patch('core.admin.generate_transcript_pdf')
    def test_generate_zip_for_multiple(self, mock_generate):
        mock_generate.return_value = b'%PDF-1.4\n%EOF'
        # create second mahasiswa
        User = get_user_model()
        u2 = User.objects.create_user(username='mhs2', password='pass', role=User.Role.ADMIN)
        from core.models import Mahasiswa
        m2 = Mahasiswa.objects.create(user=u2, nim='2025002')

        request = self.factory.post('/admin/core/mahasiswa/')
        request.user = self.superuser
        qs = Mahasiswa.objects.filter(pk__in=[self.mhs.pk, m2.pk])
        resp = self.admin.generate_transcript_pdf(request, qs)
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp['Content-Type'], 'application/zip')
        self.assertIn('transcripts.zip', resp['Content-Disposition'])
