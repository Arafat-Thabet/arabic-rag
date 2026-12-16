from django.urls import path

from .views import AskView, QueryHistoryView

app_name = "qa"

urlpatterns = [
    path("ask/", AskView.as_view(), name="ask"),
    path("queries/", QueryHistoryView.as_view(), name="query_history"),
]
