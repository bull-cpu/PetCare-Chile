
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)
from servicios.frontend_views import api_frontend

urlpatterns = [
    path('admin/', admin.site.urls),

     path(
        'api/token/',
        TokenObtainPairView.as_view(),
        name='token_obtain_pair'
    ),
    path(
        'api/token/refresh/',
        TokenRefreshView.as_view(),
        name='token_refresh'
    ),

    path('', include('servicios.urls')),
    path("usuarios/", include("usuarios.urls")),
    path("api/", include("servicios.api_urls")),
    path("frontend-api/", api_frontend, name="api_frontend"),
]

if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )
