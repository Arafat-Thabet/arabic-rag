from django.contrib import admin

from .models import QueryLog


@admin.register(QueryLog)
class QueryLogAdmin(admin.ModelAdmin):
    list_display = ("question", "user", "source_file", "latency_ms", "created_at")
    list_filter = ("source_file", "created_at")
    search_fields = ("question", "user__email")
    readonly_fields = ("user", "question", "source_file", "latency_ms", "created_at")
