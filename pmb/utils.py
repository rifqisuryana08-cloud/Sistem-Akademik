from sqlalchemy.orm import Session
from sqlalchemy.exc import OperationalError
from . import models


def generate_nim(tahun: int, kode_prodi: str, db: Session) -> str:
    """Generate a thread-safe sequential NIM for given year and program code.

    Format: YYYY[KODE]-XXXX e.g. 2025ABC-0001

    Implementation notes:
    - Uses a dedicated `nim_sequence` table to store the last used sequence per (year, kode_prodi).
    - Performs the increment inside a transaction with SELECT ... FOR UPDATE when supported.
    - Retries a few times on locking errors.
    """
    attempts = 5
    for attempt in range(attempts):
        try:
            # Obtain (and lock if DB supports it) the sequence row for this year+program
            row = (
                db.query(models.NIMSequence)
                .filter_by(year=tahun, kode_prodi=kode_prodi)
                .with_for_update(nowait=True)
                .one_or_none()
            )
            if row is None:
                # create initial sequence starting at 1
                row = models.NIMSequence(year=tahun, kode_prodi=kode_prodi, last_seq=1)
                db.add(row)
                # flush so the row has an id and is visible to the DB
                db.flush()
                seq = 1
            else:
                # increment sequence
                row.last_seq = (row.last_seq or 0) + 1
                db.flush()
                seq = row.last_seq

            nim = f"{tahun}{kode_prodi}-{seq:04d}"
            return nim

        except OperationalError:
            # lock or operational error; rollback and retry
            db.rollback()
            if attempt == attempts - 1:
                raise
            continue
        except Exception:
            # for other exceptions, rollback and re-raise
            db.rollback()
            raise

    raise RuntimeError("Failed to generate NIM after retries")
