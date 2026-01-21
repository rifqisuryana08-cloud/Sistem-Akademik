"""Create Attendance model"""
from django.db import migrations, models
import django.db.models.deletion

class Migration(migrations.Migration):

    dependencies = [
        ('core', '0008_create_payment'),
    ]

    operations = [
        migrations.CreateModel(
            name='Attendance',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('scanned_at', models.DateTimeField(auto_now_add=True)),
                ('status', models.CharField(max_length=20, choices=[('HADIR', 'Hadir'), ('TERLAMBAT', 'Terlambat')])),
                ('message', models.CharField(blank=True, max_length=255, null=True)),
                ('jadwal', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='attendances', to='core.jadwalkuliah')),
                ('mahasiswa', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='attendances', to='core.mahasiswa')),
            ],
            options={
                'unique_together': {('mahasiswa', 'jadwal', 'scanned_at')},
                'ordering': ['-scanned_at'],
            },
        ),
    ]
