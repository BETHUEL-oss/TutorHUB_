from django.contrib import admin
from .models import Lesson

# Register your models here.
@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    list_display = ['title', 'tutor', 'created_at', 'updated_at']
    list_filter = ['created_at', 'tutor']
    search_fields = ['title', 'description']
    readonly_fields = ['created_at', 'updated_at']

    fieldsets = (
        ('Basic Information', {
            'fields': ('title', 'description', 'tutor')
        }),
        ('Media', {
            'fields': ('video_url', 'video_file')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )