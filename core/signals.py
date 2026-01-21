from django.db.models.signals import pre_save
from django.dispatch import receiver

from .models import KRSDetail, GradeHistory
from .middleware.current_user import get_current_user


@receiver(pre_save, sender=KRSDetail)
def audit_krsdetail_change(sender, instance: KRSDetail, **kwargs):
    """On update to a KRSDetail, record changes to nilai_angka or nilai_huruf.

    We use pre_save to compare the existing DB state with the incoming instance.
    The current user (if any) is taken from `core.middleware.current_user.get_current_user()`.
    """
    if not instance.pk:
        return  # new record, not an update

    try:
        old = sender.objects.get(pk=instance.pk)
    except sender.DoesNotExist:
        return

    changed_fields = {}
    if old.nilai_angka != instance.nilai_angka:
        changed_fields['nilai_angka'] = {'old': old.nilai_angka, 'new': instance.nilai_angka}
    if old.nilai_huruf != instance.nilai_huruf:
        changed_fields['nilai_huruf'] = {'old': old.nilai_huruf, 'new': instance.nilai_huruf}

    if not changed_fields:
        return

    user = get_current_user()
    reason = getattr(instance, '_change_reason', None)

    GradeHistory.objects.create(
        grade=instance,
        old_value={k: v['old'] for k, v in changed_fields.items()},
        new_value={k: v['new'] for k, v in changed_fields.items()},
        changed_by=user,
        reason=reason,
    )
