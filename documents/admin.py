from django.contrib import admin
from .models import DocumentRequest

@admin.register(DocumentRequest)
class DocumentRequestAdmin(admin.ModelAdmin):
    list_display = (
        "request_code",
        "name",
        "document_type",
        "status",
        "date_requested",
    )
    search_fields = ("request_code", "name")
    list_filter = ("status", "document_type")