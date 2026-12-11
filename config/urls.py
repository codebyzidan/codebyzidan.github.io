"""Root URL configuration for Zids.id.

Built-in Django Admin (`/admin/`) is intentionally not exposed;
all site administration is handled via the custom dashboard at `/dashboard/`.
"""

from django.conf import settings
from django.conf.urls.static import static
from django.urls import include, path

urlpatterns = [
    path('', include('core.urls')),
    path('portfolio/', include('portfolio.urls')),
    path('dashboard/', include('dashboard.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
