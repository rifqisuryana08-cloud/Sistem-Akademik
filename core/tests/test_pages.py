from django.test import TestCase, Client
from django.contrib.auth import get_user_model

class PagesRenderTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.admin = User.objects.create_superuser(username='page_admin', password='PageAdmin123!')
        # create student safely: create user with role=ADMIN so save won't auto-create Mahasiswa
        UserRole = getattr(User, 'Role', None)
        if UserRole is not None:
            self.student = User.objects.create_user(username='page_student', password='PageStudent123!', role=UserRole.ADMIN)
        else:
            self.student = User.objects.create_user(username='page_student', password='PageStudent123!')
        try:
            # create unique nim
            from core.models import Mahasiswa
            existing = set(Mahasiswa.objects.values_list('nim', flat=True))
            nim = None
            for i in range(1,1000):
                c = f'2030{i:03d}'
                if c not in existing:
                    nim = c
                    break
            if nim:
                Mahasiswa.objects.create(user=self.student, nim=nim, angkatan=2030, prodi='TI')
                self.student.role = 'MAHASISWA'
                self.student.save()
        except Exception:
            pass
        self.client = Client()

    def test_admin_pages_render(self):
        self.client.login(username='page_admin', password='PageAdmin123!')
        resp = self.client.get('/grades/')
        self.assertEqual(resp.status_code, 200)
        resp = self.client.get('/billing/')
        self.assertEqual(resp.status_code, 200)
        resp = self.client.get('/attendance/qr/')
        self.assertEqual(resp.status_code, 200)

    def test_student_pages_render(self):
        self.client.login(username='page_student', password='PageStudent123!')
        resp = self.client.get('/grades/')
        self.assertEqual(resp.status_code, 200)
        resp = self.client.get('/billing/')
        self.assertEqual(resp.status_code, 200)
        resp = self.client.get('/attendance/history/')
        self.assertEqual(resp.status_code, 200)
