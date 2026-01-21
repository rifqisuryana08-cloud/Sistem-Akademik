from django.test import SimpleTestCase

from core.utils.schedule import detect_schedule_conflict


class ScheduleConflictTests(SimpleTestCase):

    def test_room_conflict(self):
        s1 = {"hari": "Senin", "jam_mulai": "08:00", "jam_selesai": "10:00", "ruangan": "R101", "dosen": "D1"}
        s2 = {"hari": "Senin", "jam_mulai": "09:30", "jam_selesai": "11:00", "ruangan": "R101", "dosen": "D2"}
        conflicts = detect_schedule_conflict([s1, s2])
        self.assertEqual(len(conflicts), 1)
        self.assertEqual(conflicts[0]["type"], "room_conflict")

    def test_lecturer_conflict(self):
        s1 = {"hari": "Selasa", "jam_mulai": "10:00", "jam_selesai": "12:00", "ruangan": "R201", "dosen": "D10"}
        s2 = {"hari": "Selasa", "jam_mulai": "11:00", "jam_selesai": "13:00", "ruangan": "R202", "dosen": "D10"}
        conflicts = detect_schedule_conflict([s1, s2])
        self.assertEqual(len(conflicts), 1)
        self.assertEqual(conflicts[0]["type"], "lecturer_conflict")

    def test_time_overlap(self):
        s1 = {"hari": "Rabu", "jam_mulai": "07:00", "jam_selesai": "08:30", "ruangan": "R301", "dosen": "D5"}
        s2 = {"hari": "Rabu", "jam_mulai": "08:00", "jam_selesai": "09:00", "ruangan": "R302", "dosen": "D6"}
        conflicts = detect_schedule_conflict([s1, s2])
        self.assertEqual(len(conflicts), 1)
        self.assertEqual(conflicts[0]["type"], "time_overlap")

    def test_no_conflict(self):
        s1 = {"hari": "Kamis", "jam_mulai": "08:00", "jam_selesai": "09:00", "ruangan": "R1", "dosen": "D1"}
        s2 = {"hari": "Kamis", "jam_mulai": "09:00", "jam_selesai": "10:00", "ruangan": "R1", "dosen": "D1"}
        conflicts = detect_schedule_conflict([s1, s2])
        self.assertEqual(len(conflicts), 0)

    def test_invalid_time_raises(self):
        s1 = {"hari": "Jumat", "jam_mulai": "10:00", "jam_selesai": "09:00", "ruangan": "R1", "dosen": "D1"}
        with self.assertRaises(ValueError):
            detect_schedule_conflict([s1])
