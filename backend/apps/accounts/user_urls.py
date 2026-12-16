from django.urls import path

from .views import UserListCreateView, UserUpdateView

app_name = "accounts"

urlpatterns = [
    path("", UserListCreateView.as_view(), name="user_list_create"),
    path("<int:pk>/", UserUpdateView.as_view(), name="user_update"),
]
