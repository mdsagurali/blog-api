from django.contrib import admin
from django.urls import path, include
from django.http import JsonResponse
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularSwaggerView,
    SpectacularRedocView,
)
from drf_spectacular.renderers import OpenApiJsonRenderer



def home(request):
    return JsonResponse({
        "message": "Welcome to Blog API",
        "status": "Running",
        "documentation": "/api/docs/",
        "redoc": "/api/redoc/",
    })

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", home, name="home"),
    # Authentication
    path("api/auth/", include("accounts.urls")),

    # Blog API
    path("api/blog/", include("blog.urls")),

    # API Schema
    path(
        "api/schema/",
        SpectacularAPIView.as_view(
            renderer_classes=[OpenApiJsonRenderer]
        ),
        name="schema",
    ),

    # Swagger UI
    path(
        "api/docs/",
        SpectacularSwaggerView.as_view(url_name="schema"),
        name="swagger-ui",
    ),

    # Redoc
    path(
        "api/redoc/",
        SpectacularRedocView.as_view(url_name="schema"),
        name="redoc",
    ),
]
