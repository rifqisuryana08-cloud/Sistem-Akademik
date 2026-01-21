from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils.translation import gettext_lazy as _
from django.core.exceptions import ValidationError
from datetime import time
from django.db import models
from django.utils import timezone
try:
    # Django 3.1+: JSONField
    from django.db.models import JSONField
except Exception:
    # Fallback for older Django
    from django.contrib.postgres.fields import JSONField


class User(AbstractUser):
    """Custom user model extensible for Admin/Dosen/Mahasiswa roles."""
    class Role(models.TextChoices):
        ADMIN = 'ADMIN', _('Admin')
        DOSEN = 'DOSEN', _('Dosen')
        MAHASISWA = 'MAHASISWA', _('Mahasiswa')

    role = models.CharField(max_length=20, choices=Role.choices, default=Role.MAHASISWA)

    def save(self, *args, **kwargs):
        creating = self._state.adding
        super().save(*args, **kwargs)
        
        if creating and self.role == self.Role.MAHASISWA:
            Mahasiswa.objects.create(user=self)

    def __str__(self) -> str:
        full = self.get_full_name()
        return f"{self.username} ({full})" if full else self.username


class Admin(models.Model):
    user = models.OneToOneField('User', on_delete=models.CASCADE, related_name='admin_profile')
    phone = models.CharField(max_length=20, blank=True, null=True)

    def __str__(self) -> str:
        return f"Admin: {self.user.username}"


class Dosen(models.Model):
    user = models.OneToOneField('User', on_delete=models.CASCADE, related_name='dosen_profile')
    nidn = models.CharField(max_length=50, unique=True)
    prodi = models.CharField(max_length=100, blank=True)
    gelar = models.CharField(max_length=100, blank=True)

    def __str__(self) -> str:
        name = self.user.get_full_name() or self.user.username
        return f"Dosen: {name}"


class Mahasiswa(models.Model):
    user = models.OneToOneField('User', on_delete=models.CASCADE, related_name='mahasiswa_profile')
    nim = models.CharField(max_length=50, unique=True)
    angkatan = models.PositiveIntegerField(blank=True, null=True)
    prodi = models.CharField(max_length=100, blank=True)
    dosen_pa = models.ForeignKey(Dosen, on_delete=models.SET_NULL, null=True, blank=True, related_name='bimbingan')

    def __str__(self) -> str:
        name = self.user.get_full_name() or self.user.username
        return f"Mahasiswa: {name}"

    def get_ipk(self, semester: str | None = None) -> float:
        """Return IPK for this student, optionally filtered by semester."""
        try:
            from .utils.grades import calculate_ipk
            return calculate_ipk(self, semester=semester)
        except Exception:
            return 0.0


class Matakuliah(models.Model):
    kode = models.CharField(max_length=20, unique=True)
    nama = models.CharField(max_length=200) 
    sks = models.PositiveSmallIntegerField(default=3)
    dosen = models.ForeignKey(Dosen, on_delete=models.SET_NULL, null=True, blank=True, related_name='matakuliah')
    prasyarat = models.ManyToManyField('self', through='MatakuliahPrerequisite', symmetrical=False)

    def __str__(self) -> str:
        return f"{self.kode} - {self.nama}"
    
    @property
    def prerequisites(self):
        """Get list of prerequisite course codes."""
        return [p.kode for p in self.prasyarat.all()]


class MatakuliahPrerequisite(models.Model):
    """Through model for course prerequisites."""
    matakuliah = models.ForeignKey(Matakuliah, on_delete=models.CASCADE, related_name='required_for')
    prasyarat = models.ForeignKey(Matakuliah, on_delete=models.CASCADE, related_name='required_by')

    class Meta:
        unique_together = [['matakuliah', 'prasyarat']]

    def __str__(self):
        return f"{self.prasyarat.kode} is required for {self.matakuliah.kode}"


class JadwalKuliah(models.Model):
    """Model for course schedules."""
    HARI_CHOICES = [
        ('Senin', 'Senin'),
        ('Selasa', 'Selasa'),
        ('Rabu', 'Rabu'),
        ('Kamis', 'Kamis'),
        ('Jumat', 'Jumat'),
    ]

    matakuliah = models.ForeignKey(Matakuliah, on_delete=models.CASCADE, related_name='jadwal')
    hari = models.CharField(max_length=10, choices=HARI_CHOICES)
    jam_mulai = models.TimeField()
    jam_selesai = models.TimeField()
    ruangan = models.CharField(max_length=50)
    semester = models.CharField(max_length=10)  # Format: 2023/1 (Ganjil) atau 2023/2 (Genap)
    
    class Meta:
        unique_together = [['matakuliah', 'hari', 'jam_mulai']]

    def __str__(self):
        return f"{self.matakuliah.kode} - {self.hari} {self.jam_mulai.strftime('%H:%M')}"


class KRS(models.Model):
    """Model for student course registration."""
    class Status(models.TextChoices):
        DRAFT = 'DRAFT', _('Draft')
        SUBMITTED = 'SUBMITTED', _('Submitted')
        APPROVED = 'APPROVED', _('Approved')
        REVISION = 'REVISION', _('Revision')

    mahasiswa = models.ForeignKey(Mahasiswa, on_delete=models.CASCADE, related_name='krs_list')
    semester = models.CharField(max_length=10)  # Format: 2023/1 (Ganjil) atau 2023/2 (Genap)
    matakuliah = models.ManyToManyField(Matakuliah, through='KRSDetail')
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.DRAFT
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "KRS"
        verbose_name_plural = "KRS"
        unique_together = [['mahasiswa', 'semester']]

    def __str__(self):
        return f"KRS {self.mahasiswa.nim} - {self.semester}"

    def clean(self):
        from .krs_validators import build_default_krs_chain
        
        # Validasi KRS menggunakan chain of validators
        validator = build_default_krs_chain()
        selected_courses = [
            {
                "id": detail.matakuliah.id,
                "kode": detail.matakuliah.kode,
                "sks": detail.matakuliah.sks,
            }
            for detail in self.krsdetail_set.all()
        ]
        
        result = validator.validate({
            "mahasiswa": self.mahasiswa,
            "semester": self.semester,
            "selected_courses": selected_courses
        })
        if not result.passed:
            raise ValidationError(result.message)

    def submit(self):
        """Submit KRS untuk approval."""
        if self.status != self.Status.DRAFT:
            raise ValidationError("KRS harus berstatus DRAFT untuk dapat disubmit")
            
        self.clean()  # Validate first
        self.status = self.Status.SUBMITTED
        self.save()

    def approve(self, dosen):
        """Approve KRS by dosen PA."""
        if self.status != self.Status.SUBMITTED:
            raise ValidationError("KRS harus berstatus SUBMITTED untuk dapat diapprove")
            
        if self.mahasiswa.dosen_pa != dosen:
            raise ValidationError("Hanya dosen PA yang dapat menyetujui KRS")
            
        self.status = self.Status.APPROVED
        self.save()

    def revise(self, dosen):
        """Request revision of KRS by dosen PA."""
        if self.status != self.Status.SUBMITTED:
            raise ValidationError("KRS harus berstatus SUBMITTED untuk dapat direvisi")
            
        if self.mahasiswa.dosen_pa != dosen:
            raise ValidationError("Hanya dosen PA yang dapat meminta revisi KRS")
            
        self.status = self.Status.REVISION
        self.save()


class KRSDetail(models.Model):
    """Model for individual course registration details."""
    class NilaiHuruf(models.TextChoices):
        A = 'A', _('A')
        B = 'B', _('B')
        C = 'C', _('C')
        D = 'D', _('D')
        E = 'E', _('E')

    krs = models.ForeignKey(KRS, on_delete=models.CASCADE)
    matakuliah = models.ForeignKey(Matakuliah, on_delete=models.CASCADE)
    nilai_angka = models.DecimalField(max_digits=4, decimal_places=2, null=True, blank=True)
    nilai_huruf = models.CharField(
        max_length=2,
        choices=NilaiHuruf.choices,
        null=True,
        blank=True
    )
    
    class Meta:
        unique_together = [['krs', 'matakuliah']]

    def __str__(self):
        return f"{self.krs} - {self.matakuliah.kode}"

    def clean(self):
        # Validate grade range
        if self.nilai_angka is not None:
            if not (0 <= self.nilai_angka <= 100):
                raise ValidationError("Nilai angka harus berada di antara 0 dan 100")


class Billing(models.Model):
    """Billing/invoice for a student for a semester."""

    class Status(models.TextChoices):
        UNPAID = 'UNPAID', _('Unpaid')
        PARTIAL = 'PARTIAL', _('Partial')
        PAID = 'PAID', _('Paid')
        OVERDUE = 'OVERDUE', _('Overdue')

    mahasiswa = models.ForeignKey(Mahasiswa, on_delete=models.CASCADE, related_name='billings')
    semester = models.CharField(max_length=10)  # Format: 2023/1
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    due_date = models.DateField()
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.UNPAID)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = [['mahasiswa', 'semester']]
        ordering = ['-created_at']

    def __str__(self):
        return f"Billing {self.mahasiswa.nim} - {self.semester} ({self.status})"


class Payment(models.Model):
    """Payment records for billings."""

    class Status(models.TextChoices):
        PENDING = 'PENDING', _('Pending')
        SUCCESS = 'SUCCESS', _('Success')
        FAILED = 'FAILED', _('Failed')

    billing = models.ForeignKey(Billing, on_delete=models.CASCADE, related_name='payments')
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    method = models.CharField(max_length=50)
    transaction_id = models.CharField(max_length=255, null=True, blank=True, unique=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Payment {self.transaction_id or self.pk} for {self.billing} ({self.status})"


class Attendance(models.Model):
    """Record of attendance scans."""

    class Status(models.TextChoices):
        HADIR = 'HADIR', _('Hadir')
        TERLAMBAT = 'TERLAMBAT', _('Terlambat')

    mahasiswa = models.ForeignKey(Mahasiswa, on_delete=models.CASCADE, related_name='attendances')
    jadwal = models.ForeignKey(JadwalKuliah, on_delete=models.CASCADE, related_name='attendances')
    scanned_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=Status.choices)
    message = models.CharField(max_length=255, blank=True, null=True)

    class Meta:
        unique_together = [['mahasiswa', 'jadwal', 'scanned_at']]
        ordering = ['-scanned_at']

    def __str__(self):
        return f"Attendance {self.mahasiswa.nim} - {self.jadwal} @ {self.scanned_at}"

class Notification(models.Model):
    """Log of notifications sent by the system."""
    class Status(models.TextChoices):
        PENDING = 'PENDING', _('Pending')
        SENT = 'SENT', _('Sent')
        FAILED = 'FAILED', _('Failed')

    recipient_email = models.EmailField(null=True, blank=True)
    recipient = models.ForeignKey('User', null=True, blank=True, on_delete=models.SET_NULL, related_name='notifications')
    subject = models.CharField(max_length=255)
    message = models.TextField()
    type = models.CharField(max_length=50, blank=True, default='schedule')
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    sent_at = models.DateTimeField(null=True, blank=True)
    schedule = models.ForeignKey('JadwalKuliah', null=True, blank=True, on_delete=models.SET_NULL, related_name='notifications')
    extra_data = JSONField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def mark_sent(self):
        self.status = self.Status.SENT
        self.sent_at = timezone.now()
        self.save(update_fields=['status', 'sent_at'])

    def mark_failed(self):
        self.status = self.Status.FAILED
        self.sent_at = timezone.now()
        self.save(update_fields=['status', 'sent_at'])


class GradeHistory(models.Model):
    """Audit history for grade changes on `KRSDetail`.

    Stores JSON snapshots of old and new values, who changed it, timestamp, and
    an optional reason.
    """
    grade = models.ForeignKey('KRSDetail', on_delete=models.CASCADE, related_name='history')
    old_value = JSONField(null=True, blank=True)
    new_value = JSONField(null=True, blank=True)
    changed_by = models.ForeignKey('User', null=True, blank=True, on_delete=models.SET_NULL, related_name='grade_changes')
    changed_at = models.DateTimeField(auto_now_add=True)
    reason = models.TextField(null=True, blank=True)

    class Meta:
        ordering = ['-changed_at']

    def __str__(self):
        who = self.changed_by.get_full_name() if self.changed_by else 'system'
        return f"GradeHistory for {self.grade_id} by {who} at {self.changed_at.isoformat()}"
