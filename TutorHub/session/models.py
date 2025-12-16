from django.db import models
from django.contrib.auth import get_user_model
from lessons.models import Lesson

User = get_user_model()


class Session(models.Model):
    student = models.ForeignKey(User, on_delete=models.CASCADE, limit_choices_to={'user_type': 'student'},
                                related_name='sessions')
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE)
    start_time = models.DateTimeField(auto_now_add=True)
    end_time = models.DateTimeField(null=True, blank=True)
    completed = models.BooleanField(default=False)
    duration = models.DurationField(null=True, blank=True)
    notes = models.TextField(blank=True, default='')

    def __str__(self):
        return f"{self.student.username} - {self.lesson.title}"

    class Meta:
        ordering = ['-start_time']