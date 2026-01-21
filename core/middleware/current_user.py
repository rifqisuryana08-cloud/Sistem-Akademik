import threading

_current = threading.local()


class CurrentUserMiddleware:
    """Middleware that stores the current request user in thread-local storage.

    This is useful for model signals that need to know which user initiated a change
    (e.g., audit logs). Keep the usage minimal and prefer explicit parameter passing
    where possible; this is a simple fallback for admin and other request-based
    operations.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        try:
            _current.user = getattr(request, 'user', None)
            return self.get_response(request)
        finally:
            # Clear after request to avoid leaking user across threads
            _current.user = None


def get_current_user():
    return getattr(_current, 'user', None)


def set_current_user(user):
    _current.user = user
