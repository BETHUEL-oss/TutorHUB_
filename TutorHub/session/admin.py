from django.contrib import admin
from .models import Session

# Register your models here.
@admin.register(Session)
class SessionAdmin(admin.ModelAdmin):
    list_display = ['student', 'lesson', 'start_time', 'completed', 'duration_display']
    list_filter = ['completed', 'start_time']
    search_fields = ['student__username', 'lesson__title']
    readonly_fields = ['start_time', 'duration']

    fieldsets = (
        ('Session Info', {
            'fields': ('student', 'lesson')
        }),
        ('Status', {
            'fields': ('completed', 'start_time', 'end_time', 'duration')
        }),
    )

    def duration_display(self, obj):
        if obj.duration:
            return str(obj.duration)
        return '-'

    duration_display.short_description = 'Duration'