import hmac
import hashlib
import json
from decimal import Decimal
from django.db import transaction
from django.conf import settings
from django.core.exceptions import PermissionDenied
from typing import Optional

from core.models import Billing, Payment


def _compute_signature(payload: dict, secret: str) -> str:
    # Create canonical JSON representation
    raw = json.dumps(payload, separators=(",", ":"), sort_keys=True)
    return hmac.new(secret.encode('utf-8'), raw.encode('utf-8'), hashlib.sha256).hexdigest()


def verify_signature(payload: dict, signature: Optional[str]) -> bool:
    secret = getattr(settings, 'PAYMENT_WEBHOOK_SECRET', None)
    if not secret or not signature:
        return False
    expected = _compute_signature({k: v for k, v in payload.items() if k != 'signature'}, secret)
    # use hmac.compare_digest for timing-attack resistant comparison
    return hmac.compare_digest(signature, expected)


@transaction.atomic
def process_payment(billing_id: int, amount: Decimal | float | str, method: str, transaction_id: Optional[str] = None, status: str = 'SUCCESS') -> Payment:
    """Process a payment for billing.

    - Creates a Payment record (status SUCCESS/FAILED based on `status` param)
    - Updates Billing.status: if total_paid < billing.amount -> PARTIAL, else PAID

    Returns the created Payment object.
    """
    billing = Billing.objects.select_for_update().get(pk=billing_id)
    amt = Decimal(str(amount))

    payment = Payment.objects.create(
        billing=billing,
        amount=amt,
        method=method,
        transaction_id=transaction_id,
        status=Payment.Status.SUCCESS if status and status.lower() in ('success', 'paid', 'completed') else Payment.Status.FAILED,
    )

    # If payment succeeded, recalc totals and update billing status
    if payment.status == Payment.Status.SUCCESS:
        from django.db.models import Sum
        total_paid = billing.payments.filter(status=Payment.Status.SUCCESS).aggregate(total=Sum('amount'))['total'] or Decimal('0')

        if total_paid < billing.amount:
            billing.status = Billing.Status.PARTIAL
        else:
            billing.status = Billing.Status.PAID
        billing.save(update_fields=['status'])

    return payment


@transaction.atomic
def handle_webhook(payload: dict) -> dict:
    """Handle incoming payment webhook.

    - Expects `payload` to include: transaction_id, amount, status, billing_id, signature
    - Verifies signature using `PAYMENT_WEBHOOK_SECRET` in settings
    - Calls `process_payment`
    - Returns a dict with {'ok': True} or raises PermissionDenied / ValueError
    """
    sig = payload.get('signature')

    # Ensure payload is dict copy without signature when verifying
    payload_copy = {k: v for k, v in payload.items()}
    if not verify_signature(payload_copy, sig):
        raise PermissionDenied('Invalid signature')

    txn = payload.get('transaction_id')
    billing_id = payload.get('billing_id') or payload.get('reference')
    if not billing_id:
        raise ValueError('Missing billing_id in payload')

    amount = Decimal(str(payload.get('amount', '0')))
    status = payload.get('status', '').lower()
    method = payload.get('method', 'webhook')

    if status in ('success', 'paid', 'completed'):
        process_payment(int(billing_id), amount, method, transaction_id=txn, status='SUCCESS')
    else:
        # Create a FAILED payment record
        from core.models import Payment as PaymentModel
        PaymentModel.objects.create(
            billing_id=billing_id,
            amount=amount,
            method=method,
            transaction_id=txn,
            status=PaymentModel.Status.FAILED,
        )

    return {'ok': True}
