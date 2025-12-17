from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import ListView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views import View
from progress.models import Progress
from .models import Session
from lessons.models import Lesson
from django.utils import timezone


# Session List View
class SessionListView(LoginRequiredMixin, ListView):
    model = Session
    template_name = 'session/session_list.html'
    context_object_name = 'sessions'

    def get_queryset(self):
        return Session.objects.filter(student=self.request.user).order_by('-start_time')


# Create Session (Function-based - simpler)
@login_required
def create_session(request, lesson_id):
    # Check if user is a student
    if request.user.user_type != 'student':
        messages.error(request, 'Only students can start sessions.')
        return redirect('lessons:detail', pk=lesson_id)

    lesson = get_object_or_404(Lesson, pk=lesson_id)

    # Check if student already has an active session for this lesson
    existing_session = Session.objects.filter(
        student=request.user,
        lesson=lesson,
        completed=False
    ).first()

    if existing_session:
        messages.info(request, 'You already have an active session for this lesson.')
        return redirect('session:detail', pk=existing_session.pk)

    # Create new session
    session = Session.objects.create(
        student=request.user,
        lesson=lesson,
        start_time=timezone.now(),
        completed=False
    )

    messages.success(request, f'Session started for "{lesson.title}"!')
    return redirect('session:detail', pk=session.pk)


# Session Detail View
@login_required
def session_detail(request, pk):
    session = get_object_or_404(Session, pk=pk, student=request.user)
    return render(request, 'session/session_detail.html', {
        'session': session,
        'lesson': session.lesson
    })


# Complete Session View
class SessionCompleteView(LoginRequiredMixin, View):
    def get(self, request, pk):
        session = get_object_or_404(Session, pk=pk, student=request.user)

        if not session.completed:
            session.completed = True
            session.end_time = timezone.now()
            session.save()

            # Update progress
            self.update_progress(request.user)
            messages.success(request, 'Session completed! Great job!')

        return redirect('progress:dashboard')

    def update_progress(self, user):
        # Get or create progress for the student
        progress, created = Progress.objects.get_or_create(student=user)

        # Calculate percentage based on completed sessions
        total_sessions = Session.objects.filter(student=user).count()
        completed_sessions = Session.objects.filter(student=user, completed=True).count()

        if total_sessions > 0:
            progress.progress_percentage = (completed_sessions / total_sessions) * 100
        else:
            progress.progress_percentage = 0

        progress.notes = f"Updated after completing session. Completion rate: {progress.progress_percentage:.1f}%"
        progress.save()

    def update_progress(self, user):
        from progress.models import Progress

        # Get or create progress for the student
        progress, created = Progress.objects.get_or_create(student=user)
        progress.update_progress()