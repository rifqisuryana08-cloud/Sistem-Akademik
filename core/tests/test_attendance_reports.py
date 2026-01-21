from django.test import TestCase
from core.services.attendance_reports import analyze_attendance_records


class AttendanceReportsTest(TestCase):
    def test_basic_analysis(self):
        records = [
            # Student A: frequent absent Monday 07:00 (3 absences out of 4)
            {'nim': 'A', 'tanggal': '2026-01-05 07:00:00', 'status': 'absent', 'hari': 'Senin', 'jam': '07:00', 'kelas': 'MK1'},
            {'nim': 'A', 'tanggal': '2026-01-12 07:00:00', 'status': 'absent', 'hari': 'Senin', 'jam': '07:00', 'kelas': 'MK1'},
            {'nim': 'A', 'tanggal': '2026-01-19 07:00:00', 'status': 'absent', 'hari': 'Senin', 'jam': '07:00', 'kelas': 'MK1'},
            {'nim': 'A', 'tanggal': '2026-01-26 07:00:00', 'status': 'hadir', 'hari': 'Senin', 'jam': '07:00', 'kelas': 'MK1'},
            # Student B: mostly present
            {'nim': 'B', 'tanggal': '2026-01-05 07:00:00', 'status': 'hadir', 'hari': 'Senin', 'jam': '07:00', 'kelas': 'MK1'},
            {'nim': 'B', 'tanggal': '2026-01-12 07:00:00', 'status': 'hadir', 'hari': 'Senin', 'jam': '07:00', 'kelas': 'MK1'},
            {'nim': 'B', 'tanggal': '2026-01-19 07:00:00', 'status': 'hadir', 'hari': 'Senin', 'jam': '07:00', 'kelas': 'MK1'},
            {'nim': 'B', 'tanggal': '2026-01-26 07:00:00', 'status': 'hadir', 'hari': 'Senin', 'jam': '07:00', 'kelas': 'MK1'},
            # Student C: mixed absence in other slot
            {'nim': 'C', 'tanggal': '2026-01-06 10:00:00', 'status': 'absent', 'hari': 'Selasa', 'jam': '10:00', 'kelas': 'MK2'},
            {'nim': 'C', 'tanggal': '2026-01-13 10:00:00', 'status': 'absent', 'hari': 'Selasa', 'jam': '10:00', 'kelas': 'MK2'},
            {'nim': 'C', 'tanggal': '2026-01-20 10:00:00', 'status': 'hadir', 'hari': 'Selasa', 'jam': '10:00', 'kelas': 'MK2'},
        ]

        out = analyze_attendance_records(records)

        # Check student summary percentages
        summary = {s['nim']: s for s in out['student_summary']}
        self.assertIn('A', summary)
        self.assertAlmostEqual(summary['A']['percent'], 25.0)
        self.assertAlmostEqual(summary['B']['percent'], 100.0)

        # Warning for A (below 75%)
        warnings = {w['nim'] for w in out['warnings']}
        self.assertIn('A', warnings)
        self.assertNotIn('B', warnings)

        # High absence slots should include MK1 Monday 07:00 (3 absences out of 8 total records across students -> but we look at per-slot total)
        slots = out['high_absence_slots']
        self.assertTrue(any(s['day'] == 'Senin' and s['hour'] == '07:00' and s['class'] == 'MK1' for s in slots))

        # Recommendations: should include student A counseling and class MK1 reschedule suggestion
        rec_msgs = [r['message'] for r in out['recommendations']]
        self.assertTrue(any('Mahasiswa A' in m for m in rec_msgs))
        self.assertTrue(any('Kelas MK1' in m for m in rec_msgs))
