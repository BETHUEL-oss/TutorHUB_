from django.db import models
from django.contrib.auth import get_user_model
from session.models import Session
from lessons.models import Lesson

User = get_user_model()


class Progress(models.Model):
    student = models.OneToOneField(User, on_delete=models.CASCADE, limit_choices_to={'user_type': 'student'},
                                   related_name='progress')
    total_sessions = models.IntegerField(default=0)
    completed_sessions = models.IntegerField(default=0)
    total_quizzes_taken = models.IntegerField(default=0)
    average_quiz_score = models.FloatField(default=0.0)
    progress_percentage = models.IntegerField(default=0)  # Overall progress 0-100
    notes = models.TextField(blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name_plural = 'Progress'

    def __str__(self):
        return f"{self.student.username}'s Progress"

    def update_progress(self):
        """Recalculate progress based on completed sessions"""
        self.total_sessions = Session.objects.filter(student=self.student).count()
        self.completed_sessions = Session.objects.filter(student=self.student, completed=True).count()

        if self.total_sessions > 0:
            self.progress_percentage = int((self.completed_sessions / self.total_sessions) * 100)
        else:
            self.progress_percentage = 0

        self.save()


class LessonProgress(models.Model):
    """Track progress per lesson for a student"""
    student = models.ForeignKey(User, on_delete=models.CASCADE, limit_choices_to={'user_type': 'student'})
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE)
    started = models.BooleanField(default=False)
    completed = models.BooleanField(default=False)
    quiz_score = models.FloatField(null=True, blank=True)
    time_spent = models.DurationField(null=True, blank=True)
    last_accessed = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['student', 'lesson']
        ordering = ['-last_accessed']

    def __str__(self):
        return f"{self.student.username} - {self.lesson.title}"