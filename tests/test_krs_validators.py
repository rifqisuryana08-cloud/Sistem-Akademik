from core.krs_validators import (
    SKSValidator,
    PrerequisiteValidator,
    ConflictValidator,
    DuplicateValidator,
    build_default_krs_chain,
    ValidationResult,
)


def make_course(id_or_code, sks=3, prereqs=None, schedules=None):
    """Return a lightweight dict representing a course for tests."""
    return {
        "id": id_or_code,
        "kode": id_or_code,
        "sks": sks,
        "prerequisites": prereqs or [],
        "schedules": schedules or [],
    }


class DummyStudent:
    def __init__(self, completed=None, enrolled=None):
        self.completed_courses = set(completed or [])
        self.current_enrollments = set(enrolled or [])


def test_sks_validator_pass():
    v = SKSValidator(max_sks=24)
    courses = [make_course('A', sks=3) for _ in range(5)]  # total 15
    ctx = {"selected_courses": courses}
    res = v.validate(ctx)
    assert isinstance(res, ValidationResult)
    assert res.passed is True


def test_sks_validator_fail():
    v = SKSValidator(max_sks=10)
    courses = [make_course('A', sks=4), make_course('B', sks=4), make_course('C', sks=4)]  # total 12
    ctx = {"selected_courses": courses}
    res = v.validate(ctx)
    assert res.passed is False
    assert 'melebihi' in (res.message or '')


def test_prerequisite_validator_pass():
    v = PrerequisiteValidator()
    course = make_course('C1', prereqs=['MATH101'])
    student = DummyStudent(completed=['MATH101'])
    ctx = {"selected_courses": [course], "mahasiswa": student}
    res = v.validate(ctx)
    assert res.passed is True


def test_prerequisite_validator_fail():
    v = PrerequisiteValidator()
    course = make_course('C2', prereqs=['PHY101', 'MATH101'])
    student = DummyStudent(completed=['MATH101'])
    ctx = {"selected_courses": [course], "mahasiswa": student}
    res = v.validate(ctx)
    assert res.passed is False
    assert 'Prasyarat' in (res.message or '')


def test_conflict_validator_pass():
    v = ConflictValidator()
    c1 = make_course('X', schedules=[{"hari": 'Senin', "jam_mulai": '08:00', "jam_selesai": '09:30'}])
    c2 = make_course('Y', schedules=[{"hari": 'Senin', "jam_mulai": '10:00', "jam_selesai": '11:30'}])
    ctx = {"selected_courses": [c1, c2]}
    res = v.validate(ctx)
    assert res.passed is True


def test_conflict_validator_fail():
    v = ConflictValidator()
    c1 = make_course('X', schedules=[{"hari": 'Selasa', "jam_mulai": '09:00', "jam_selesai": '10:30'}])
    c2 = make_course('Y', schedules=[{"hari": 'Selasa', "jam_mulai": '10:00', "jam_selesai": '11:00'}])
    ctx = {"selected_courses": [c1, c2]}
    res = v.validate(ctx)
    assert res.passed is False
    assert 'bentrok' in (res.message or '')


def test_duplicate_validator_pass():
    v = DuplicateValidator()
    student = DummyStudent(enrolled=['MATH101'])
    c = make_course('PHY101')
    ctx = {"selected_courses": [c], "mahasiswa": student}
    res = v.validate(ctx)
    assert res.passed is True


def test_duplicate_validator_fail():
    v = DuplicateValidator()
    student = DummyStudent(enrolled=['MATH101'])
    c = make_course('MATH101')
    ctx = {"selected_courses": [c], "mahasiswa": student}
    res = v.validate(ctx)
    assert res.passed is False
    assert 'Sudah terdaftar' in (res.message or '')


def test_chain_stops_on_failure():
    # build chain SKS -> Prereq -> Conflict -> Duplicate
    chain = build_default_krs_chain(max_sks=24)
    # create a course that violates prerequisite
    c = make_course('Cfail', prereqs=['REQ1'])
    student = DummyStudent(completed=[])
    # Also create a conflicting schedule that would trigger conflict validator if reached
    c_conflict = make_course('Cconf', schedules=[{"hari": 'Rabu', "jam_mulai": '09:00', "jam_selesai": '11:00'}])
    # put both courses; prereq should fail first
    ctx = {"selected_courses": [c, c_conflict], "mahasiswa": student}
    res = chain.validate(ctx)
    assert res.passed is False
    # message should mention prasyarat (i.e., failure came from PrerequisiteValidator)
    assert 'Prasyarat' in (res.message or '')
