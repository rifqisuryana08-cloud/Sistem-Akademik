from __future__ import annotations

from typing import Any, Callable, Dict, List
from django.core.mail import send_mail
from django.conf import settings
from django.contrib.auth import get_user_model
from django.db import transaction
from .models import Notification

User = get_user_model()


class ScheduleSubject:
    def __init__(self):
        self._observers: List[Callable[[Dict[str, Any]], None]] = []

    def attach(self, observer: Callable[[Dict[str, Any]], None]) -> None:
        if observer not in self._observers:
            self._observers.append(observer)

    def detach(self, observer: Callable[[Dict[str, Any]], None]) -> None:
        if observer in self._observers:
            self._observers.remove(observer)

    def notify(self, event_type: str, data: Dict[str, Any]) -> None:
        event = {'type': event_type, 'data': data}
        for obs in list(self._observers):
            try:
                obs.update(event)
            except Exception:
                # Observers should be resilient; failures should not stop notification
                continue


class BaseObserver:
    def update(self, event: Dict[str, Any]) -> None:
        raise NotImplementedError()


class StudentObserver(BaseObserver):
    """Notify students affected by a schedule change.

    Strategy: find Mahasiswa who have the Matakuliah in their KRS (via KRSDetail)
    and send an email to their user.email if present.
    """

    def update(self, event: Dict[str, Any]) -> None:
        data = event['data']
        schedule = data.get('schedule')
        if schedule is None:
            return

        try:
            from .models import KRSDetail
        except Exception:
            return

        matakuliah = getattr(schedule, 'matakuliah', None)
        if matakuliah is None:
            return

        details = KRSDetail.objects.filter(matakuliah=matakuliah)
        recipients = []
        for detail in details.select_related('krs__mahasiswa__user'):
            user = getattr(detail.krs.mahasiswa, 'user', None)
            if user and user.email:
                recipients.append((user, user.email))

        if not recipients:
            return

        subject = f"Jadwal berubah untuk {matakuliah.kode}"
        message = (
            f"Terdapat perubahan pada jadwal matakuliah {matakuliah.nama} ({matakuliah.kode}).\n"
            f"Detail: hari {schedule.hari}, {schedule.jam_mulai} - {schedule.jam_selesai}, ruangan {schedule.ruangan}."
        )

        # create Notification records and send emails transactionally where possible
        for user, email in recipients:
            notif = Notification.objects.create(
                recipient=user,
                recipient_email=email,
                subject=subject,
                message=message,
                type='schedule',
                schedule=getattr(schedule, 'pk', None) and schedule or None,
                extra_data={'action': data.get('action')}
            )
            try:
                send_mail(subject, message, getattr(settings, 'DEFAULT_FROM_EMAIL', 'no-reply@example.com'), [email])
                notif.mark_sent()
            except Exception:
                notif.mark_failed()


class LecturerObserver(BaseObserver):
    """Notify lecturer of the course when schedule changes."""

    def update(self, event: Dict[str, Any]) -> None:
        data = event['data']
        schedule = data.get('schedule')
        if schedule is None:
            return

        matakuliah = getattr(schedule, 'matakuliah', None)
        if matakuliah is None:
            return

        dosen = getattr(matakuliah, 'dosen', None)
        if not dosen:
            return

        user = getattr(dosen, 'user', None)
        if not user or not user.email:
            return

        subject = f"Jadwal {matakuliah.kode} diubah"
        message = (
            f"Jadwal untuk matakuliah {matakuliah.nama} ({matakuliah.kode}) telah berubah.\n"
            f"Detail: hari {schedule.hari}, {schedule.jam_mulai} - {schedule.jam_selesai}, ruangan {schedule.ruangan}."
        )

        notif = Notification.objects.create(
            recipient=user,
            recipient_email=user.email,
            subject=subject,
            message=message,
            type='schedule_lecturer',
            schedule=getattr(schedule, 'pk', None) and schedule or None,
            extra_data={'action': data.get('action')}
        )
        try:
            send_mail(subject, message, getattr(settings, 'DEFAULT_FROM_EMAIL', 'no-reply@example.com'), [user.email])
            notif.mark_sent()
        except Exception:
            notif.mark_failed()


# Global subject instance that can be used by signal handlers
schedule_subject = ScheduleSubject()

__all__ = [
    'ScheduleSubject',
    'BaseObserver',
    'StudentObserver',
    'LecturerObserver',
    'schedule_subject',
]
