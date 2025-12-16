#  incase of any errors you can get the previous version in windows + V
from django.shortcuts import render
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib import messages
from django.urls import reverse_lazy
from .models import Lesson
from .forms import LessonForm


class LessonListView(LoginRequiredMixin, ListView):  # Added LoginRequiredMixin
    model = Lesson
    template_name = 'lessons/lesson_list.html'  # More descriptive name
    context_object_name = 'lessons'  # Added for clarity
    paginate_by = 10  # Optional: pagination

    def get_queryset(self):
        # Students see all lessons, tutors see only their own
        if self.request.user.user_type == 'tutor':
            return Lesson.objects.filter(tutor=self.request.user).order_by('-created_at')
        return Lesson.objects.all().order_by('-created_at')


class LessonDetailView(LoginRequiredMixin, DetailView):
    model = Lesson
    template_name = 'lessons/lesson_detail.html'  # More descriptive name
    context_object_name = 'lesson'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['is_tutor'] = self.request.user == self.object.tutor
        context['quiz_list'] = self.object.quiz_set.all()  # Combined both methods
        return context
    # REMOVED duplicate get_context_data method


class LessonCreateView(LoginRequiredMixin, UserPassesTestMixin, CreateView):
    model = Lesson
    form_class = LessonForm
    template_name = 'lessons/lesson_form.html'  # Use same template for create/update

    # Removed success_url - will use get_absolute_url from model

    def form_valid(self, form):
        form.instance.tutor = self.request.user
        messages.success(self.request, 'Lesson created successfully!')  # Added success message
        return super().form_valid(form)

    def test_func(self):
        return self.request.user.user_type == 'tutor'


class LessonUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Lesson
    form_class = LessonForm
    template_name = 'lessons/lesson_form.html'  # Use same template as create

    # Removed success_url - will use get_absolute_url from model

    def get_queryset(self):
        # Only allow tutors to update their own lessons
        return Lesson.objects.filter(tutor=self.request.user)

    def form_valid(self, form):
        messages.success(self.request, 'Lesson updated successfully!')  # Added success message
        return super().form_valid(form)

    def test_func(self):
        lesson = self.get_object()
        return self.request.user == lesson.tutor


class LessonDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Lesson
    template_name = 'lessons/lesson_confirm_delete.html'  # More descriptive name
    success_url = reverse_lazy('accounts:dashboard')  # Changed to dashboard

    def get_queryset(self):
        # Only allow tutors to delete their own lessons
        return Lesson.objects.filter(tutor=self.request.user)

    def test_func(self):
        lesson = self.get_object()
        return self.request.user == lesson.tutor

    def delete(self, request, *args, **kwargs):
        messages.success(self.request, 'Lesson deleted successfully!')  # Added success message
        return super().delete(request, *args, **kwargs)