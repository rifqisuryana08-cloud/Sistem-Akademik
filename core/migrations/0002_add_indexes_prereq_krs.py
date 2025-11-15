from django.db import migrations


def create_indexes(apps, schema_editor):
    """Create recommended indexes only if the referenced tables exist.

    Using a python migration avoids sqlite errors when the target tables are not
    present yet (CREATE INDEX on non-existent table raises)."""
    connection = schema_editor.connection
    try:
        tables = connection.introspection.table_names()
    except Exception:
        # fallback: try querying sqlite_master
        tables = []
        try:
            cur = connection.cursor()
            cur.execute("SELECT name FROM sqlite_master WHERE type='table';")
            tables = [r[0] for r in cur.fetchall()]
        except Exception:
            tables = []

    if 'matakuliah_prerequisite' in tables:
        schema_editor.execute(
            "CREATE INDEX IF NOT EXISTS idx_matkul_prereq_matkul ON matakuliah_prerequisite(matakuliah_id);"
        )
        schema_editor.execute(
            "CREATE INDEX IF NOT EXISTS idx_matkul_prereq_prereq ON matakuliah_prerequisite(prereq_matakuliah_id);"
        )

    if 'krs' in tables:
        schema_editor.execute(
            "CREATE INDEX IF NOT EXISTS idx_krs_mahasiswa_semester_matkul_grade ON krs (mahasiswa_id, semester_id, matakuliah_id, grade);"
        )


def drop_indexes(apps, schema_editor):
    # DROP INDEX IF EXISTS is safe across DBs that support it; swallow errors otherwise
    try:
        schema_editor.execute("DROP INDEX IF EXISTS idx_matkul_prereq_matkul;")
    except Exception:
        pass
    try:
        schema_editor.execute("DROP INDEX IF EXISTS idx_matkul_prereq_prereq;")
    except Exception:
        pass
    try:
        schema_editor.execute("DROP INDEX IF EXISTS idx_krs_mahasiswa_semester_matkul_grade;")
    except Exception:
        pass


class Migration(migrations.Migration):

    dependencies = [
        ("core", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(create_indexes, reverse_code=drop_indexes),
    ]
