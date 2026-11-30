from django.contrib import admin
from django.http import JsonResponse
from django.urls import path, include

from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

from accounts.serializers import CustomTokenObtainPairSerializer


def health_check(request):
    return JsonResponse({
        "status": "ok",
        "service": "NexStore API",
    })


urlpatterns = [
    path("health/", health_check, name="health_check"),

    path("admin/", admin.site.urls),

    path(
        "api/auth/token/",
        TokenObtainPairView.as_view(
            serializer_class=CustomTokenObtainPairSerializer
        ),
        name="token_obtain_pair",
    ),

    path(
        "api/auth/token/refresh/",
        TokenRefreshView.as_view(),
        name="token_refresh",
    ),

    path("api/accounts/", include("accounts.urls")),
    path("api/warehouse/", include("warehouse.urls")),
    path("api/shuttle/", include("shuttle.urls")),
    path("api/dashboard/", include("dashboard.urls")),
]