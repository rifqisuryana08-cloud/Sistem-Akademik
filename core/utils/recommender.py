from __future__ import annotations

from typing import Dict, Iterable, List, Tuple
import datetime

from .schedule import _to_minutes


def _overlap(a_start: int, a_end: int, b_start: int, b_end: int) -> bool:
    return a_start < b_end and b_start < a_end


def recommend_alternatives(
    conflict: Dict,
    available_slots: Iterable[Dict],
    buffer_minutes: int = 30,
    semester: str | None = None,
    top_n: int = 3,
) -> List[Dict]:
    """Recommend alternative schedule slots.

    conflict: dict with keys: 'matakuliah_id', 'hari', 'jam' ("HH:MM-HH:MM"), 'students'
    available_slots: iterable of dicts {'hari','jam','ruangan','kapasitas'}
    """

    from core.models import JadwalKuliah, KRSDetail, Matakuliah

    # parse conflict
    c_day = conflict.get('hari')
    c_start_str, c_end_str = [s.strip() for s in conflict.get('jam').split('-')]
    c_start = _to_minutes(c_start_str)
    c_students = int(conflict.get('students', 0))
    matakuliah_id = conflict.get('matakuliah_id')

    # get lecturer schedule intervals
    lect_intervals = []
    if matakuliah_id:
        try:
            mk = Matakuliah.objects.get(pk=matakuliah_id)
            dosen = getattr(mk, 'dosen', None)
            if dosen:
                qs = JadwalKuliah.objects.filter(matakuliah__dosen=dosen)
                for j in qs:
                    lect_intervals.append((j.hari, _to_minutes(j.jam_mulai), _to_minutes(j.jam_selesai)))
        except Matakuliah.DoesNotExist:
            mk = None
            dosen = None
    else:
        mk = None
        dosen = None

    candidates = []

    # gather student KRS details for the course in the given semester
    student_krs_map = {}
    if matakuliah_id and semester:
        details = KRSDetail.objects.filter(matakuliah_id=matakuliah_id, krs__semester=semester).select_related('krs__mahasiswa')
        student_ids = {d.krs.mahasiswa_id for d in details}
    elif matakuliah_id:
        details = KRSDetail.objects.filter(matakuliah_id=matakuliah_id).select_related('krs__mahasiswa')
        student_ids = {d.krs.mahasiswa_id for d in details}
    else:
        student_ids = set()

    # prefetch schedules of students
    student_schedules = {}
    if student_ids:
        sj = JadwalKuliah.objects.filter(matakuliah__krsdetail__krs__mahasiswa_id__in=student_ids).select_related('matakuliah')
        for s in sj:
            # map by mahasiswa id: for each KRSDetail pointing to that matakuliah, add schedule
            for d in s.matakuliah.krsdetail_set.all():
                mid = d.krs.mahasiswa_id
                if mid in student_ids:
                    student_schedules.setdefault(mid, []).append((s.hari, _to_minutes(s.jam_mulai), _to_minutes(s.jam_selesai)))

    for slot in available_slots:
        if slot.get('kapasitas', 0) < c_students:
            continue

        s_start, s_end = [_to_minutes(t.strip()) for t in slot['jam'].split('-')]

        # lecturer conflict check
        lect_conflict = any(slot['hari'] == li[0] and _overlap(s_start, s_end, li[1], li[2]) for li in lect_intervals)

        # student impact: count students whose other schedules overlap this slot
        impacted = 0
        buffer_violations = 0
        for mid, scheds in student_schedules.items():
            has_overlap = False
            has_buffer_violation = False
            for h, a, b in scheds:
                if h != slot['hari']:
                    # check buffer across different day not necessary
                    continue
                if _overlap(s_start, s_end, a, b):
                    has_overlap = True
                # buffer check: need at least buffer_minutes between either end
                if abs(s_start - b) < buffer_minutes or abs(s_end - a) < buffer_minutes:
                    has_buffer_violation = True
            if has_overlap:
                impacted += 1
            if has_buffer_violation:
                buffer_violations += 1

        # buffer check for lecturer schedules
        lect_buffer_violation = 0
        for h, a, b in lect_intervals:
            if h != slot['hari']:
                continue
            if abs(s_start - b) < buffer_minutes or abs(s_end - a) < buffer_minutes:
                lect_buffer_violation = 1

        # scoring
        score = 0
        if lect_conflict:
            score += 1000
        # penalize based on impacted students and buffer violations
        score += impacted * 5
        score += buffer_violations * 3
        score += lect_buffer_violation * 50
        # day penalty
        if slot['hari'] != c_day:
            score += 20
        # time preference
        if s_start < 12 * 60:
            score += 0
        elif s_start < 16 * 60:
            score += 5
        else:
            score += 10
        # time distance penalty
        score += abs(s_start - c_start) / 10.0

        reasons = []
        reasons.append(f"kapasitas {slot.get('kapasitas')} cukup")
        reasons.append("tidak bentrok dengan dosen" if not lect_conflict else "bentrok dengan dosen")
        reasons.append(f"terdampak {impacted} mahasiswa")
        if buffer_violations:
            reasons.append(f"{buffer_violations} student buffer violation(s)")
        if lect_buffer_violation:
            reasons.append("lecturer buffer violation")
        reasons.append("hari sama → minimal disruption" if slot['hari'] == c_day else "hari berbeda → pot. gangguan lebih besar")
        if s_start < 12 * 60:
            reasons.append("slot pagi (prioritas)")

        candidates.append((score, slot, "; ".join(reasons)))

    candidates.sort(key=lambda x: x[0])
    results = []
    for score, slot, reason in candidates[:top_n]:
        results.append({
            'hari': slot['hari'],
            'jam': slot['jam'],
            'ruangan': slot['ruangan'],
            'score': score,
            'reason': reason,
        })

    return results


__all__ = ['recommend_alternatives']
