from django.db import models
from django.urls import reverse
from django.contrib.auth import get_user_model
import re

User = get_user_model()


class Lesson(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    tutor = models.ForeignKey(User, on_delete=models.CASCADE, limit_choices_to={'user_type': 'tutor'})
    video_file = models.FileField(upload_to='uploads/videos/', blank=True)
    video_url = models.URLField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('lessons:detail', kwargs={'pk': self.pk})

    def get_embed_url(self):
        """Convert YouTube URL to embed format with better validation"""
        if not self.video_url:
            return None

        # Extract video ID from various YouTube URL formats
        patterns = [
            r'(?:https?:\/\/)?(?:www\.)?youtube\.com\/watch\?v=([a-zA-Z0-9_-]{11})',
            r'(?:https?:\/\/)?(?:www\.)?youtu\.be\/([a-zA-Z0-9_-]{11})',
            r'(?:https?:\/\/)?(?:www\.)?youtube\.com\/embed\/([a-zA-Z0-9_-]{11})',
            r'(?:https?:\/\/)?(?:www\.)?youtube\.com\/v\/([a-zA-Z0-9_-]{11})',
        ]

        for pattern in patterns:
            match = re.search(pattern, self.video_url)
            if match:
                video_id = match.group(1)
                return f'https://www.youtube.com/embed/{video_id}?rel=0'

        # If no pattern matches, check if it's already an embed URL
        if 'youtube.com/embed/' in self.video_url:
            return self.video_url

        # Return None if URL format is invalid
        return None