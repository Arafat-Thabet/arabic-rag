from django.urls import path

from .views import DocumentDeleteView, DocumentListCreateView, ReindexDocumentsView

app_name = "documents"

urlpatterns = [
    path("", DocumentListCreateView.as_view(), name="document_list_create"),
    path("reindex/", ReindexDocumentsView.as_view(), name="document_reindex"),
    path("<int:pk>/", DocumentDeleteView.as_view(), name="document_delete"),
]
