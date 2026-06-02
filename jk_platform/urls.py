from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('complexes.urls')),
    path('users/', include('users.urls')),
    path('analytics/', include('analytics.urls')),
    path('analytics/', include('analytics.urls')),
    path('mail/', include('mail.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)