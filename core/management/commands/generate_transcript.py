from django.core.management.base import BaseCommand, CommandError
from django.conf import settings
from pathlib import Path

from core.models import Mahasiswa
from core.utils.transcript import build_transcript_context, render_transcript_html, generate_transcript_pdf


class Command(BaseCommand):
    help = 'Generate transcript PDF for a Mahasiswa (by NIM or PK)'

    def add_arguments(self, parser):
        parser.add_argument('identifier', help='Mahasiswa PK or NIM')
        parser.add_argument('--logo', help='Path to university logo image (optional)', default=None)
        parser.add_argument('--out', help='Output PDF path', default=None)

    def handle(self, *args, **options):
        ident = options['identifier']
        logo = options.get('logo')
        out = options.get('out')

        mahasiswa = None
        try:
            # try PK first
            mahasiswa = Mahasiswa.objects.get(pk=int(ident))
        except Exception:
            try:
                mahasiswa = Mahasiswa.objects.get(nim=ident)
            except Mahasiswa.DoesNotExist:
                raise CommandError('Mahasiswa not found with given PK or NIM')

        ctx = build_transcript_context(mahasiswa, logo_path=logo)
        html = render_transcript_html(ctx)

        # default output path
        if not out:
            out_dir = Path(settings.BASE_DIR) / 'tmp'
            out_dir.mkdir(parents=True, exist_ok=True)
            out = str(out_dir / f"transcript_{mahasiswa.nim}.pdf")

        self.stdout.write(f'Generating PDF to {out}...')
        try:
            generate_transcript_pdf(html, output_path=out)
            self.stdout.write(self.style.SUCCESS(f'Transcript written to {out}'))
        except Exception as exc:
            raise CommandError(f'Failed to generate PDF: {exc}')
