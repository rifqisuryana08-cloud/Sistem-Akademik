from django.test import TestCase, override_settings
from django.core import mail
import datetime

from django.contrib.auth import get_user_model

from core.models import Dosen, Mahasiswa, Matakuliah, KRS, KRSDetail, JadwalKuliah
from core.models import Notification


@override_settings(EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend', DEFAULT_FROM_EMAIL='no-reply@test')
class ScheduleNotificationTests(TestCase):

    def setUp(self):
        User = get_user_model()
        # lecturer (set role to DOSEN to avoid auto-creating Mahasiswa)
        self.lecturer_user = User.objects.create_user(username='lect1', password='pass', email='lect1@example.com', role=User.Role.DOSEN)
        self.dosen = Dosen.objects.create(user=self.lecturer_user, nidn='D100')

        # student: create user without MAHASISWA role to avoid auto-creation, then create Mahasiswa manually
        self.student_user = User.objects.create_user(username='mhs1', password='pass', email='mhs1@example.com', role=User.Role.ADMIN)
        self.mahasiswa = Mahasiswa.objects.create(user=self.student_user, nim='MHS100', angkatan=2023, prodi='TI')

        # course
        self.mk = Matakuliah.objects.create(kode='MK001', nama='Algoritma', sks=3, dosen=self.dosen)

        # student registered the course via KRS
        self.krs = KRS.objects.create(mahasiswa=self.mahasiswa, semester='2025/1')
        KRSDetail.objects.create(krs=self.krs, matakuliah=self.mk)

    def test_schedule_create_sends_notifications(self):
        # ensure outbox empty
        mail.outbox.clear()

        j = JadwalKuliah.objects.create(matakuliah=self.mk, hari='Senin', jam_mulai=datetime.time(8,0), jam_selesai=datetime.time(10,0), ruangan='R1')

        # both lecturer and student should receive emails
        self.assertEqual(len(mail.outbox), 2)
        subjects = {m.subject for m in mail.outbox}
        self.assertIn('Jadwal berubah untuk MK001', subjects)
        self.assertIn('Jadwal MK001 diubah', subjects)
        # and two Notification records should be created and marked SENT
        notifs = Notification.objects.filter(type__in=['schedule', 'schedule_lecturer'])
        self.assertEqual(notifs.count(), 2)
        self.assertTrue(all(n.status == Notification.Status.SENT for n in notifs))

    def test_schedule_update_sends_notifications(self):
        j = JadwalKuliah.objects.create(matakuliah=self.mk, hari='Senin', jam_mulai=datetime.time(8,0), jam_selesai=datetime.time(10,0), ruangan='R1')
        mail.outbox.clear()
        # remove notifications created by the initial create so we can assert only update-generated ones
        Notification.objects.all().delete()

        j.ruangan = 'R2'
        j.save()

        # again two emails (student + lecturer)
        self.assertEqual(len(mail.outbox), 2)
        # ensure notifications recorded
        notifs = Notification.objects.filter(type__in=['schedule', 'schedule_lecturer'])
        self.assertEqual(notifs.count(), 2)
        self.assertTrue(all(n.status == Notification.Status.SENT for n in notifs))
