from django.contrib import admin
from .models import Application


@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ['candidate_name', 'candidate_email', 'job', 'score', 'applied_at']
    list_filter = ['job']
    search_fields = ['candidate_name', 'candidate_email']
    ordering = ['-score']
