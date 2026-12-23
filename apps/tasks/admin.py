from django.contrib import admin

from .models import Task


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "user",
        "is_completed",
        "due_date",
        "created_at",
    )
    list_filter = ("is_completed", "created_at", "due_date")
    search_fields = ("title", "description", "user__username")
    list_select_related = ("user",)
    ordering = ("-created_at",)
