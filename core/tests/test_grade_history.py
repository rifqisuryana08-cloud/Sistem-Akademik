from django.test import TestCase
from django.contrib.auth import get_user_model

from core.middleware.current_user import set_current_user
from core.models import Mahasiswa, Matakuliah, KRS, KRSDetail, GradeHistory


class GradeHistoryTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.admin = User.objects.create_superuser(username='admin', password='pw', email='a@b.c')
        # Create a user without auto-creating Mahasiswa, then create Mahasiswa explicitly
        u = User.objects.create_user(username='mhs1', password='pass', role=User.Role.ADMIN)
        from core.models import Mahasiswa
        self.mhs = Mahasiswa.objects.create(user=u, nim='2025001')
        # Mark the user as MAHASISWA after creating Mahasiswa to avoid auto-create collisions
        u.role = User.Role.MAHASISWA
        u.save()

        self.mat = Matakuliah.objects.create(kode='MK101', nama='Dasar', sks=3)
        self.krs = KRS.objects.create(mahasiswa=self.mhs, semester='2025/1')
        self.detail = KRSDetail.objects.create(krs=self.krs, matakuliah=self.mat, nilai_huruf='B')

    def test_grade_change_creates_history(self):
        # Set current user so signal records changed_by
        set_current_user(self.admin)
        try:
            self.detail.nilai_huruf = 'A'
            self.detail._change_reason = 'Perbaikan nilai'
            self.detail.save()
        finally:
            set_current_user(None)

        hist = GradeHistory.objects.filter(grade=self.detail)
        self.assertEqual(hist.count(), 1)
        h = hist.first()
        self.assertEqual(h.old_value.get('nilai_huruf'), 'B')
        self.assertEqual(h.new_value.get('nilai_huruf'), 'A')
        self.assertEqual(h.changed_by, self.admin)
        self.assertEqual(h.reason, 'Perbaikan nilai')

    def test_grade_history_view_permissions(self):
        # admin can view
        self.client.login(username='admin', password='pw')
        resp = self.client.get(f'/mahasiswa/{self.mhs.pk}/grade-history/')
        self.assertEqual(resp.status_code, 200)

        # another mahasiswa cannot view
        User = get_user_model()
        u2 = User.objects.create_user(username='mhs2', password='pw', role=User.Role.ADMIN)
        m2 = Mahasiswa.objects.create(user=u2, nim='2025002')
        u2.role = get_user_model().Role.MAHASISWA
        u2.save()
        self.client.login(username='mhs2', password='pw')
        resp = self.client.get(f'/mahasiswa/{self.mhs.pk}/grade-history/')
        self.assertEqual(resp.status_code, 403)

        # owner can view
        self.client.login(username='mhs1', password='pass')
        resp = self.client.get(f'/mahasiswa/{self.mhs.pk}/grade-history/')
        self.assertEqual(resp.status_code, 200)
