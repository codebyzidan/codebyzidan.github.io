"""Global template context processor for Zids.id public pages."""

from django.db.utils import OperationalError, ProgrammingError
from django.utils import timezone

from core.models import SiteSettings


def site_context(request):
    """Inject singleton SiteSettings and prebuilt WhatsApp URLs into templates."""
    try:
        site_settings = SiteSettings.get_solo()
    except (OperationalError, ProgrammingError):
        site_settings = SiteSettings()

    wa_urls = {
        'default': site_settings.get_wa_url(site_settings.wa_msg_default),
        'new': site_settings.get_wa_url(site_settings.wa_msg_new),
        'improve': site_settings.get_wa_url(site_settings.wa_msg_improve),
        'consult': site_settings.get_wa_url(site_settings.wa_msg_consult),
    }

    return {
        'site_settings': site_settings,
        'wa_urls': wa_urls,
        'current_year': timezone.localdate().year,
    }
