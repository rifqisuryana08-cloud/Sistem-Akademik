from django.core.management.base import BaseCommand, CommandError

from core.models import JadwalKuliah
from core.utils.schedule import detect_schedule_conflict


class Command(BaseCommand):
    help = 'Detect schedule conflicts across all JadwalKuliah records'

    def add_arguments(self, parser):
        parser.add_argument('--hari', type=str, help='Optional: filter by hari (e.g., Senin)')

    def handle(self, *args, **options):
        hari = options.get('hari')
        qs = JadwalKuliah.objects.all()
        if hari:
            qs = qs.filter(hari=hari)

        schedules = []
        for j in qs:
            # JadwalKuliah doesn't have a direct 'dosen' field; use related Matakuliah.dosen
            dosen_val = None
            if j.matakuliah and j.matakuliah.dosen:
                dosen_val = j.matakuliah.dosen.nidn

            schedules.append({
                'id': j.pk,
                'hari': j.hari,
                'jam_mulai': j.jam_mulai,
                'jam_selesai': j.jam_selesai,
                'ruangan': j.ruangan,
                'dosen': dosen_val,
                'matakuliah': str(j.matakuliah),
            })

        conflicts = detect_schedule_conflict(schedules)
        if not conflicts:
            self.stdout.write(self.style.SUCCESS('No schedule conflicts detected.'))
            return

        self.stdout.write(self.style.WARNING(f'{len(conflicts)} conflict(s) detected:'))
        for i, c in enumerate(conflicts, start=1):
            a = c['affected_schedules'][0]
            b = c['affected_schedules'][1]
            self.stdout.write(
                f"{i}. {c['type']}: {a.get('matakuliah')} (id:{a.get('id')}) "
                f"<-> {b.get('matakuliah')} (id:{b.get('id')}) on {a.get('hari')}"
            )

        # Exit with non-zero code to indicate conflicts found
        raise CommandError(f"{len(conflicts)} schedule conflict(s) detected")
