from __future__ import annotations

from typing import Optional

from core.models import KRSDetail


GRADE_LETTER_TO_4 = {
    'A': 4.0,
    'B': 3.0,
    'C': 2.0,
    'D': 1.0,
    'E': 0.0,
}


def _numeric_from_detail(detail: KRSDetail) -> Optional[float]:
    """Convert a KRSDetail to numeric grade in 0..4 scale.

    - If nilai_angka present (0..100), map to 0..4 by (nilai_angka / 100) * 4.
    - Else map nilai_huruf via GRADE_LETTER_TO_4.
    Returns None if no grade available.
    """
    if detail.nilai_angka is not None:
        try:
            return float(detail.nilai_angka) / 25.0
        except Exception:
            return None
    if detail.nilai_huruf:
        return GRADE_LETTER_TO_4.get(detail.nilai_huruf, None)
    return None


def calculate_ipk(mahasiswa, semester: Optional[str] = None) -> float:
    """Calculate IPK for a student.

    Rules:
    - IPK = Σ(SKS × Nilai) / Σ(SKS)
    - Only include courses passed (nilai >= D)
    - If a course is repeated, use the highest numeric grade
    - If no passed courses, return 0.0
    - Optional: filter by semester (only consider grades from that semester)
    """
    # Fetch KRSDetail for this mahasiswa
    qs = KRSDetail.objects.filter(krs__mahasiswa=mahasiswa)
    if semester:
        qs = qs.filter(krs__semester=semester)

    # Build best grade per matakuliah
    best_per_course = {}
    for detail in qs.select_related('matakuliah'):
        num = _numeric_from_detail(detail)
        if num is None:
            continue
        # passing threshold: D == 1.0 or greater
        if num < 1.0:
            continue
        mid = detail.matakuliah_id
        if mid not in best_per_course or num > best_per_course[mid][0]:
            best_per_course[mid] = (num, detail.matakuliah.sks)

    if not best_per_course:
        return 0.0

    total_weighted = 0.0
    total_sks = 0
    for num, sks in best_per_course.values():
        total_weighted += sks * num
        total_sks += sks

    if total_sks == 0:
        return 0.0

    ipk = total_weighted / total_sks
    return round(ipk, 2)


__all__ = ['calculate_ipk']
