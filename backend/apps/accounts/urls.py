from django.urls import path

from .views import MeView, ObtainTokenPairView, RefreshTokenView

app_name = "accounts"

urlpatterns = [
    path("token/", ObtainTokenPairView.as_view(), name="token_obtain_pair"),
    path("refresh/", RefreshTokenView.as_view(), name="token_refresh"),
    path("me/", MeView.as_view(), name="me"),
]
