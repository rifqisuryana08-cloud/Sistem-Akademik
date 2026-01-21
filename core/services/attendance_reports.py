from typing import List, Dict, Any, Tuple
from decimal import Decimal
from datetime import datetime
from collections import defaultdict, Counter

# Helper to parse date/time strings into datetime

def _parse_datetime(value: str):
    if not value:
        return None
    formats = ['%Y-%m-%d %H:%M:%S', '%Y-%m-%dT%H:%M:%S', '%Y-%m-%d %H:%M', '%d/%m/%Y %H:%M', '%Y-%m-%d']
    for fmt in formats:
        try:
            return datetime.strptime(value, fmt)
        except Exception:
            continue
    # try ISO
    try:
        return datetime.fromisoformat(value)
    except Exception:
        return None


PRESENT_STATUSES = set(['hadir', 'terlambat', 'present', 'on time', 'ontime'])
ABSENT_STATUSES = set(['absent', 'alpa', 'absen', 'tidak hadir', 'absen', 'no-show'])


def analyze_attendance_records(records: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Analyze attendance records and return structured insights.

    Expected record fields (flexible):
    - nim (required)
    - tanggal (optional, date or datetime string)
    - status (required: 'hadir', 'terlambat', 'absent', etc)
    - hari (optional: day name, e.g., 'Senin')
    - jam (optional: '07:00')
    - kelas or matakuliah or course (optional: class identifier)

    Returns a dict with:
    - student_summary: list of {nim, total_sessions, present_sessions, percent}
    - warnings: list of {nim, percent}
    - high_absence_slots: list of {day, hour, class, absent_rate, total_sessions}
    - recommendations: list of structured messages
    """
    # Aggregate per-student
    student_totals = Counter()
    student_present = Counter()

    # Slot metrics: key by (day, hour, class)
    slot_totals = Counter()
    slot_absent = Counter()

    # Per-student slot absent counts to identify frequent absences per pattern
    student_slot_absent = defaultdict(Counter)

    # Normalize and process records
    for r in records:
        nim = (r.get('nim') or r.get('NIM') or '').strip()
        if not nim:
            continue
        status_raw = (r.get('status') or '').strip().lower()
        # Determine present vs absent
        is_present = status_raw in PRESENT_STATUSES
        is_absent = status_raw in ABSENT_STATUSES or (status_raw == 'absent')

        # Extract day and hour
        day = r.get('hari') or r.get('day')
        time_str = r.get('jam') or r.get('time') or r.get('hour')
        kelas = r.get('kelas') or r.get('matakuliah') or r.get('course') or r.get('class')

        # If day or time missing, try to parse tanggal
        dt = None
        if (not day or not time_str) and r.get('tanggal'):
            dt = _parse_datetime(str(r.get('tanggal')))
            if dt:
                # Map weekday to Indonesian names (Mon=0 -> Senin)
                weekdays = ['Senin', 'Selasa', 'Rabu', 'Kamis', 'Jumat', 'Sabtu', 'Minggu']
                day = day or weekdays[dt.weekday()]
                time_str = time_str or dt.strftime('%H:%M')

        hour = None
        if time_str:
            try:
                hour = time_str.strip()[:5]
            except Exception:
                hour = None

        # Update student totals
        student_totals[nim] += 1
        if is_present:
            student_present[nim] += 1
        elif not is_present and not is_absent:
            # Treat unknown as absent
            is_absent = True

        # Update slot metrics
        slot_key = (day or 'UNKNOWN', hour or 'UNKNOWN', kelas or 'UNKNOWN')
        slot_totals[slot_key] += 1
        if is_absent:
            slot_absent[slot_key] += 1
            student_slot_absent[nim][slot_key] += 1

    # Build student summary
    student_summary = []
    warnings = []

    for nim, total in student_totals.items():
        present = student_present.get(nim, 0)
        percent = (present / total * 100) if total else 0.0
        percent = round(percent, 2)
        student_summary.append({'nim': nim, 'total_sessions': total, 'present_sessions': present, 'percent': percent})
        if percent < 75.0:
            warnings.append({'nim': nim, 'percent': percent})

    # Analyze slots for high absence rate
    high_absence_slots = []
    for slot, total in slot_totals.items():
        absent = slot_absent.get(slot, 0)
        absent_rate = absent / total if total else 0.0
        if total >= 3 and absent_rate >= 0.3:  # threshold: min 3 sessions and >=30% absent
            day, hour, kelas = slot
            high_absence_slots.append({
                'day': day,
                'hour': hour,
                'class': kelas,
                'absent_rate': round(absent_rate * 100, 2),
                'total_sessions': total,
                'absent_count': absent,
            })

    # Sort by highest absent_rate
    high_absence_slots = sorted(high_absence_slots, key=lambda x: x['absent_rate'], reverse=True)

    # Generate recommendations
    recommendations = []
    # Student-level recommendations
    for nim, slot_counts in student_slot_absent.items():
        for slot, absent_count in slot_counts.items():
            if absent_count >= 2:  # frequent absence in same slot
                day, hour, kelas = slot
                msg = f"Mahasiswa {nim} sering absent {day} jam {hour} → hubungi untuk konseling"
                recommendations.append({'type': 'student_counsel', 'nim': nim, 'day': day, 'hour': hour, 'message': msg})
    # Class-level recommendations
    for s in high_absence_slots:
        msg = f"Kelas {s['class']} di jam {s['hour']} absen rate {s['absent_rate']}% → pertimbangkan reschedule"
        recommendations.append({'type': 'class_reschedule', 'class': s['class'], 'hour': s['hour'], 'message': msg})

    result = {
        'student_summary': student_summary,
        'warnings': warnings,
        'high_absence_slots': high_absence_slots,
        'recommendations': recommendations,
    }

    return result
