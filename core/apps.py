from django.apps import AppConfig


class CoreConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'core'
    verbose_name = "Core"

    def ready(self):
        # Attach observers and connect signals for schedule notifications
        try:
            from django.db.models.signals import post_save, post_delete
            from .models import JadwalKuliah
            from .notifications import schedule_subject, StudentObserver, LecturerObserver

            # Attach observers only once
            if not hasattr(self, '_observers_attached'):
                schedule_subject.attach(StudentObserver())
                schedule_subject.attach(LecturerObserver())
                self._observers_attached = True

            def _on_jadwal_saved(sender, instance, created, **kwargs):
                action = 'created' if created else 'updated'
                schedule_subject.notify('SCHEDULE_CHANGED', {'action': action, 'schedule': instance})

            def _on_jadwal_deleted(sender, instance, **kwargs):
                schedule_subject.notify('SCHEDULE_CHANGED', {'action': 'deleted', 'schedule': instance})

            post_save.connect(_on_jadwal_saved, sender=JadwalKuliah, dispatch_uid='jadwal_saved_notify')
            post_delete.connect(_on_jadwal_deleted, sender=JadwalKuliah, dispatch_uid='jadwal_deleted_notify')
            # Import signals to register KRSDetail audit handlers
            try:
                from . import signals  # noqa: F401
            except Exception:
                pass

            # Setup billing scheduler to run at semester starts
            try:
                from datetime import date
                from django.conf import settings
                try:
                    from apscheduler.schedulers.background import BackgroundScheduler
                except Exception:
                    BackgroundScheduler = None

                if BackgroundScheduler and not hasattr(self, '_billing_scheduler_started'):
                    scheduler = BackgroundScheduler(timezone=getattr(settings, 'TIME_ZONE', 'UTC') or 'UTC')
                    from .services.billing import generate_billing_for_semester

                    schedule_cfg = getattr(settings, 'BILLING_SCHEDULE', [
                        {'month': 1, 'day': 1, 'term': 1},
                        {'month': 7, 'day': 1, 'term': 2},
                    ])

                    def _make_job_func(term, month, day):
                        def job_func():
                            year = date.today().year
                            semester = f"{year}/{term}"
                            start_date = date(year, month, day)
                            try:
                                generate_billing_for_semester(semester, start_date)
                            except Exception:
                                # Avoid breaking app startup if billing job errors
                                pass
                        return job_func

                    for cfg in schedule_cfg:
                        job_id = f"billing_create_term{cfg['term']}"
                        scheduler.add_job(
                            _make_job_func(cfg['term'], cfg['month'], cfg['day']),
                            trigger='cron',
                            month=cfg['month'],
                            day=cfg['day'],
                            hour=0,
                            minute=0,
                            id=job_id,
                            replace_existing=True,
                        )
                    scheduler.start()
                    self._billing_scheduler_started = True
            except Exception:
                pass
        except Exception:
            # Avoid breaking startup if imports or registration fail in certain environments
            pass
