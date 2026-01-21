from django.core.management.base import BaseCommand, CommandError
from datetime import datetime
from django.utils.dateparse import parse_date
from core.services.billing import generate_billing_for_semester


class Command(BaseCommand):
    help = 'Generate billing records for given semester. Example: --semester 2026/1 --start 2026-01-10'

    def add_arguments(self, parser):
        parser.add_argument('--semester', required=True, help='Semester string in format YYYY/X (e.g., 2026/1)')
        parser.add_argument('--start', required=False, help='Semester start date (YYYY-MM-DD). Defaults to today if omitted.')

    def handle(self, *args, **options):
        semester = options['semester']
        start_raw = options.get('start')
        if start_raw:
            start_date = parse_date(start_raw)
            if not start_date:
                raise CommandError('Invalid date format for --start. Use YYYY-MM-DD')
        else:
            start_date = datetime.utcnow().date()

        created = generate_billing_for_semester(semester, start_date)
        self.stdout.write(self.style.SUCCESS(f'Created {len(created)} billing(s) for semester {semester}'))
