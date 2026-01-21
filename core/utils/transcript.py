import base64
import mimetypes
from typing import List, Dict, Any

from django.template.loader import render_to_string
from django.contrib.staticfiles import finders

from core.models import Mahasiswa, KRS, KRSDetail
from core.utils.grades import _numeric_from_detail


def _read_css_inline(path: str) -> str:
    p = finders.find(path)
    if not p:
        return ''
    try:
        with open(p, 'r', encoding='utf-8') as fh:
            return fh.read()
    except Exception:
        return ''


def _to_data_uri(img_path: str) -> str | None:
    try:
        with open(img_path, 'rb') as fh:
            data = fh.read()
        mime, _ = mimetypes.guess_type(img_path)
        if not mime:
            mime = 'application/octet-stream'
        b64 = base64.b64encode(data).decode('ascii')
        return f"data:{mime};base64,{b64}"
    except Exception:
        return None


def build_transcript_context(mahasiswa: Mahasiswa, logo_path: str | None = None) -> Dict[str, Any]:
    """Build a context dict suitable for rendering the transcript template.

    Gathers KRS and KRSDetail for the student, groups by semester, and computes mutu.
    """
    # get all KRS for mahasiswa, order by semester
    krs_list = KRS.objects.filter(mahasiswa=mahasiswa).order_by('semester')
    semesters: List[Dict[str, Any]] = []
    total_sks = 0
    total_mutu = 0.0

    for krs in krs_list:
        details = KRSDetail.objects.filter(krs=krs).select_related('matakuliah')
        courses = []
        for d in details:
            num = _numeric_from_detail(d)
            mutu = None
            if num is not None:
                mutu = round(num * d.matakuliah.sks, 2)
                # Only count passed courses for totals (same rule as IPK)
                if num >= 1.0:
                    total_sks += d.matakuliah.sks
                    total_mutu += mutu

            courses.append({
                'kode': d.matakuliah.kode,
                'nama': d.matakuliah.nama,
                'sks': d.matakuliah.sks,
                'nilai_angka': float(d.nilai_angka) if d.nilai_angka is not None else None,
                'nilai_huruf': d.nilai_huruf,
                'mutu': mutu,
            })

        semesters.append({'name': krs.semester, 'courses': courses})

    ipk = mahasiswa.get_ipk()

    # predikat (simple rule): Cum Laude >= 3.5, Sangat Memuaskan >= 3.0, Memuaskan >=2.5, Cukup otherwise
    if ipk >= 3.5:
        predikat = 'Dengan Pujian (Cum Laude)'
    elif ipk >= 3.0:
        predikat = 'Sangat Memuaskan'
    elif ipk >= 2.5:
        predikat = 'Memuaskan'
    else:
        predikat = 'Cukup'

    inline_css = _read_css_inline('core/transcript.css')
    logo_data_uri = None
    if logo_path:
        logo_data_uri = _to_data_uri(logo_path)

    return {
        'student': mahasiswa,
        'semesters': semesters,
        'totals': {'total_sks': total_sks, 'ipk': ipk, 'predikat': predikat},
        'inline_css': inline_css,
        'logo_data_uri': logo_data_uri,
    }


def render_transcript_html(context: Dict[str, Any]) -> str:
    return render_to_string('core/transcript.html', context)


def generate_transcript_pdf(html: str, output_path: str | None = None) -> bytes:
    """Generate PDF bytes from HTML using WeasyPrint.

    If output_path is provided, the PDF will be written to the given path and the
    returned bytes will also be returned.
    """
    try:
        from weasyprint import HTML
    except Exception as exc:
        raise RuntimeError('WeasyPrint is required to generate PDF. Install with: pip install weasyprint') from exc

    html_obj = HTML(string=html)
    pdf_bytes = html_obj.write_pdf()
    if output_path:
        with open(output_path, 'wb') as fh:
            fh.write(pdf_bytes)
    return pdf_bytes


__all__ = ['build_transcript_context', 'render_transcript_html', 'generate_transcript_pdf']
