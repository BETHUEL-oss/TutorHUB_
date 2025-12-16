# progress/views.py (Updated with Correct Field Names)
from django.views.generic import DetailView, TemplateView
from django.contrib.auth.mixins import LoginRequiredMixin
from .models import Progress
from session.models import Session
import json
from datetime import timedelta
from django.utils import timezone


class ProgressDashboardView(LoginRequiredMixin, DetailView):
    model = Progress
    template_name = 'progress/dashboard.html'

    def get_object(self):
        progress, created = Progress.objects.get_or_create(student=self.request.user)
        return progress

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Fetch small data: Last 10 completed sessions for chart
        recent_sessions = Session.objects.filter(
            student=self.request.user,
            completed=True
        ).order_by('-end_time')[:10]  # Max 10 points

        # Prepare chart data: Dates and a fixed 100% per completion (or custom metric)
        labels = [s.end_time.strftime('%Y-%m-%d') for s in recent_sessions]
        data = [100 for _ in recent_sessions]  # Simple: 100% per completed session

        # Or aggregate weekly: If more data, group by week
        if len(recent_sessions) > 10:
            # Example aggregation (keep small)
            start_date = timezone.now() - timedelta(days=70)  # ~10 weeks
            weekly_data = {}
            for s in recent_sessions:
                week = s.end_time.strftime('%Y-%W')
                weekly_data[week] = weekly_data.get(week, 0) + 1  # Count completions per week
            labels = list(weekly_data.keys())[-10:]  # Last 10 weeks
            data = [weekly_data[label] * 10 for label in labels]  # Scale for percentage-like

        context['chart_data'] = json.dumps({
            'labels': labels,
            'datasets': [{
                'label': 'Completion Progress',
                'data': data,
                'borderColor': '#B2D8B2',
                'backgroundColor': 'rgba(178, 216, 178, 0.2)',
            }]
        })

        # Daily sessions count
        today = timezone.now().date()
        context['daily_sessions'] = Session.objects.filter(student=self.request.user, start_time__date=today).count()

        return context

class ReportView(LoginRequiredMixin, TemplateView):
    template_name = 'progress/report.html'