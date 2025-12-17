from django.views.generic import TemplateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages
from django.db.models import Count, Avg, Q
from django.utils import timezone
from datetime import timedelta
import json

from .models import Progress, LessonProgress
from session.models import Session
from lessons.models import Lesson
from accounts.models import User


class ProgressDashboardView(LoginRequiredMixin, TemplateView):
    template_name = 'progress/dashboard.html'

    def dispatch(self, request, *args, **kwargs):
        # Redirect tutors to tutor analytics
        if request.user.user_type == 'tutor':
            return redirect('progress:tutor_analytics')
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Get or create progress
        progress, created = Progress.objects.get_or_create(student=self.request.user)
        progress.update_progress()

        context['progress'] = progress

        # Get all sessions
        sessions = Session.objects.filter(student=self.request.user).order_by('-start_time')
        context['sessions'] = sessions[:10]  # Recent 10 sessions

        # Get lesson progress
        lesson_progress = LessonProgress.objects.filter(student=self.request.user).select_related('lesson')
        context['lesson_progress'] = lesson_progress

        # Calculate stats
        context['total_lessons_started'] = lesson_progress.filter(started=True).count()
        context['total_lessons_completed'] = lesson_progress.filter(completed=True).count()
        context['total_time_spent'] = sum(
            (s.end_time - s.start_time for s in sessions.filter(completed=True, end_time__isnull=False)),
            timedelta()
        )

        # Chart data - Last 7 days activity
        chart_data = self.get_weekly_activity_data()
        context['chart_data'] = json.dumps(chart_data)

        # Recent activity
        context['recent_activity'] = self.get_recent_activity()

        return context

    def get_weekly_activity_data(self):
        """Get session activity for the last 7 days"""
        today = timezone.now().date()
        labels = []
        data = []

        for i in range(6, -1, -1):
            date = today - timedelta(days=i)
            labels.append(date.strftime('%a'))
            count = Session.objects.filter(
                student=self.request.user,
                start_time__date=date
            ).count()
            data.append(count)

        return {
            'labels': labels,
            'datasets': [{
                'label': 'Sessions',
                'data': data,
                'backgroundColor': 'rgba(59, 130, 246, 0.5)',
                'borderColor': 'rgb(59, 130, 246)',
                'borderWidth': 2,
                'tension': 0.4
            }]
        }

    def get_recent_activity(self):
        """Get recent learning activity"""
        activities = []

        # Recent sessions
        recent_sessions = Session.objects.filter(
            student=self.request.user
        ).order_by('-start_time')[:5]

        for session in recent_sessions:
            activities.append({
                'type': 'session',
                'title': session.lesson.title,
                'status': 'Completed' if session.completed else 'In Progress',
                'date': session.start_time,
                'icon': '✓' if session.completed else '⏳'
            })

        return sorted(activities, key=lambda x: x['date'], reverse=True)


class TutorAnalyticsView(LoginRequiredMixin, TemplateView):
    template_name = 'progress/tutor_analytics.html'

    def dispatch(self, request, *args, **kwargs):
        # Only tutors can access this
        if request.user.user_type != 'tutor':
            messages.error(request, 'Only tutors can access analytics.')
            return redirect('progress:dashboard')
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Get tutor's lessons
        lessons = Lesson.objects.filter(tutor=self.request.user)
        context['lessons'] = lessons

        # Overall stats
        total_students = Session.objects.filter(
            lesson__tutor=self.request.user
        ).values('student').distinct().count()

        total_sessions = Session.objects.filter(lesson__tutor=self.request.user).count()
        completed_sessions = Session.objects.filter(
            lesson__tutor=self.request.user,
            completed=True
        ).count()

        context['total_students'] = total_students
        context['total_sessions'] = total_sessions
        context['completed_sessions'] = completed_sessions
        context['completion_rate'] = int((completed_sessions / total_sessions * 100)) if total_sessions > 0 else 0

        # Per-lesson analytics
        lesson_stats = []
        for lesson in lessons:
            sessions_count = Session.objects.filter(lesson=lesson).count()
            unique_students = Session.objects.filter(lesson=lesson).values('student').distinct().count()
            completed = Session.objects.filter(lesson=lesson, completed=True).count()

            lesson_stats.append({
                'lesson': lesson,
                'total_sessions': sessions_count,
                'unique_students': unique_students,
                'completed_sessions': completed,
                'completion_rate': int((completed / sessions_count * 100)) if sessions_count > 0 else 0
            })

        context['lesson_stats'] = lesson_stats

        # Chart data - Students over time
        chart_data = self.get_student_growth_data()
        context['chart_data'] = json.dumps(chart_data)

        # Most popular lessons
        context['popular_lessons'] = lessons.annotate(
            session_count=Count('session')
        ).order_by('-session_count')[:5]

        return context

    def get_student_growth_data(self):
        """Get new students per week for last 8 weeks"""
        today = timezone.now().date()
        labels = []
        data = []

        for i in range(7, -1, -1):
            week_start = today - timedelta(days=(i * 7))
            week_end = week_start + timedelta(days=6)

            labels.append(week_start.strftime('%b %d'))

            # Count unique students who started sessions this week
            count = Session.objects.filter(
                lesson__tutor=self.request.user,
                start_time__date__gte=week_start,
                start_time__date__lte=week_end
            ).values('student').distinct().count()

            data.append(count)

        return {
            'labels': labels,
            'datasets': [{
                'label': 'Active Students',
                'data': data,
                'backgroundColor': 'rgba(34, 197, 94, 0.5)',
                'borderColor': 'rgb(34, 197, 94)',
                'borderWidth': 2,
                'tension': 0.4
            }]
        }


class ReportView(LoginRequiredMixin, TemplateView):
    template_name = 'progress/report.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        if self.request.user.user_type == 'student':
            # Student detailed report
            progress = Progress.objects.get_or_create(student=self.request.user)[0]
            context['progress'] = progress

            sessions = Session.objects.filter(student=self.request.user)
            context['total_sessions'] = sessions.count()
            context['completed_sessions'] = sessions.filter(completed=True).count()

            # Time analysis
            completed_with_time = sessions.filter(completed=True, end_time__isnull=False)
            if completed_with_time.exists():
                total_time = sum(
                    (s.end_time - s.start_time for s in completed_with_time),
                    timedelta()
                )
                context['total_time'] = total_time
                context['average_time'] = total_time / completed_with_time.count()

        else:
            # Tutor report
            lessons = Lesson.objects.filter(tutor=self.request.user)
            context['total_lessons'] = lessons.count()
            context['total_reach'] = Session.objects.filter(
                lesson__tutor=self.request.user
            ).values('student').distinct().count()

        return context