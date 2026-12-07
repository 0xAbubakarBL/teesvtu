from django.conf import settings
from django.core.exceptions import ImproperlyConfigured


CPS_API_BASE_URL = settings.CPS_API_BASE_URL


def cps_headers():
    if not settings.CPS_API_KEY:
        raise ImproperlyConfigured("Set CPS_API_KEY before using CPS services.")
    return {
        "apikey": settings.CPS_API_KEY,
        "Content-Type": "application/json",
    }
