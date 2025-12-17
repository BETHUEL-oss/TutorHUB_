from django.contrib import admin
from .models import Progress, LessonProgress
# Register your models here.
@admin.register(Progress)
class ProgressAdmin(admin.ModelAdmin):
    list_display = ['student', 'progress_percentage', 'completed_sessions', 'total_sessions', 'updated_at']
    list_filter = ['updated_at']
    search_fields = ['student__username']
    readonly_fields = ['updated_at']

    fieldsets = (
        ('Student', {
            'fields': ('student',)
        }),
        ('Statistics', {
            'fields': ('total_sessions', 'completed_sessions', 'total_quizzes_taken', 'average_quiz_score',
                       'progress_percentage')
        }),
        ('Notes', {
            'fields': ('notes', 'updated_at')
        }),
    )


@admin.register(LessonProgress)
class LessonProgressAdmin(admin.ModelAdmin):
    list_display = ['student', 'lesson', 'started', 'completed', 'quiz_score', 'last_accessed']
    list_filter = ['started', 'completed', 'last_accessed']
    search_fields = ['student__username', 'lesson__title']
    readonly_fields = ['last_accessed']