# Optional dependency `qrcode`. Provide fallback using Pillow if missing.
try:
    import qrcode
    def _make_qr(token: str):
        return qrcode.make(token)
except Exception:
    from PIL import Image, ImageDraw
    def _make_qr(token: str):
        # Simple fallback: small white image with token snippet as text
        img = Image.new('RGB', (400, 400), color='white')
        draw = ImageDraw.Draw(img)
        # Draw first 150 chars of token to avoid overflow
        text = token if len(token) <= 150 else token[:150] + '...'
        draw.text((10, 10), text, fill='black')
        return img

import jwt
from datetime import datetime, timedelta
from io import BytesIO
from django.conf import settings
from typing import Tuple, Any


def generate_attendance_qr(schedule_id: int, valid_minutes: int = 15) -> Tuple[Any, str]:
    """Generate a QR (PIL Image) and signed JWT token for attendance.

    Payload contains: schedule_id, iat (issued at), exp (expiry)
    Returns (PIL Image, token_string)
    """
    now = datetime.utcnow()
    payload = {
        'schedule_id': int(schedule_id),
        'iat': now,
        'exp': now + timedelta(minutes=valid_minutes),
    }

    secret = getattr(settings, 'ATTENDANCE_SECRET', settings.SECRET_KEY)
    token = jwt.encode(payload, secret, algorithm='HS256')
    # PyJWT may return bytes in some versions
    if isinstance(token, bytes):
        token = token.decode('utf-8')

    # Generate QR image (or fallback image)
    qr = _make_qr(token)
    return qr, token


def token_to_png_bytes(token: str) -> bytes:
    """Convert token string to PNG bytes for HTTP response."""
    img = _make_qr(token)
    buf = BytesIO()
    img.save(buf, format='PNG')
    buf.seek(0)
    return buf.read()