from django.contrib import admin
from django.urls import include, path

from apps.qa.views import HealthView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/auth/", include(("apps.accounts.urls", "accounts"), namespace="accounts")),
    path("api/users/", include(("apps.accounts.user_urls", "accounts_users"), namespace="accounts_users")),
    path("api/documents/", include("apps.documents.urls")),
    path("api/", include("apps.qa.urls")),
    path("api/health/", HealthView.as_view(), name="health"),
]
