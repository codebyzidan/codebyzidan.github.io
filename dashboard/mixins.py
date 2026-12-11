"""Access control helpers for Custom Admin Dashboard."""

from functools import wraps

from django.conf import settings
from django.contrib.auth.views import redirect_to_login
from django.core.exceptions import PermissionDenied


def is_dashboard_staff(user):
    """Return True if user is authenticated and either staff or superuser."""
    return bool(user and user.is_authenticated and (user.is_staff or user.is_superuser))


def staff_required(view_func):
    """Require authenticated staff/superuser; redirect guests to login, return 403 for non-staff."""

    @wraps(view_func)
    def _wrapped(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect_to_login(request.get_full_path(), settings.LOGIN_URL)
        if not (request.user.is_staff or request.user.is_superuser):
            raise PermissionDenied('Akun Anda tidak memiliki akses ke Dashboard Admin.')
        return view_func(request, *args, **kwargs)

    return _wrapped


class StaffRequiredMixin:
    """CBV mixin enforcing staff/superuser access to the Custom Admin Dashboard."""

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect_to_login(request.get_full_path(), settings.LOGIN_URL)
        if not (request.user.is_staff or request.user.is_superuser):
            raise PermissionDenied('Akun Anda tidak memiliki akses ke Dashboard Admin.')
        return super().dispatch(request, *args, **kwargs)
