from django.contrib import admin
from .models import Quiz, Question

# Register your models here.
class QuestionInline(admin.TabularInline):
    model = Question
    extra = 1
    fields = ['text', 'answer', 'order']


@admin.register(Quiz)
class QuizAdmin(admin.ModelAdmin):
    list_display = ['title', 'lesson', 'created_at', 'question_count']
    list_filter = ['created_at']
    search_fields = ['title', 'lesson__title']
    inlines = [QuestionInline]

    def question_count(self, obj):
        return obj.questions.count()

    question_count.short_description = 'Questions'


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ['text_preview', 'quiz', 'answer', 'order']
    list_filter = ['quiz']
    search_fields = ['text', 'answer']

    def text_preview(self, obj):
        return obj.text[:50] + '...' if len(obj.text) > 50 else obj.text

    text_preview.short_description = 'Question'