from django.contrib import admin

from .models import Chunk, Document


class ChunkInline(admin.TabularInline):
    model = Chunk
    extra = 0
    fields = ("position", "text")
    readonly_fields = ("position", "text")
    can_delete = False


@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = ("filename", "title", "uploaded_by", "updated_at")
    search_fields = ("filename", "title")
    readonly_fields = ("content_hash", "created_at", "updated_at")
    inlines = (ChunkInline,)
