from django.db import models
from accounts.models import User
from session.models import Session

# Create your models here.
class Progress(models.Model):
    student = models.ForeignKey(User, on_delete=models.CASCADE, limit_choices_to={'user_type': 'student'})
    session = models.ForeignKey(Session, on_delete=models.CASCADE, null=True, blank=True)
    progress_percentage = models.IntegerField(default=0)  # 0-100
    notes = models.TextField(blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.student} Progress"