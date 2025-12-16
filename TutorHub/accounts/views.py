from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.urls import reverse_lazy
from django.views.generic import TemplateView
from django.views.generic.edit import UpdateView
from django.contrib.auth.views import LoginView, LogoutView
from .forms import RegistrationForm, ProfileForm
from .models import User
from lessons.models import Lesson
from session.models import Session
from django.contrib import messages
from django.views.generic import TemplateView

# Create your views here.
class CustomLoginView(LoginView):
    template_name = 'accounts/login.html'

    def get_success_url(self):
        # Redirect based on user type
        if self.request.user.user_type == 'tutor':
            return reverse_lazy('accounts:dashboard')  # or 'lessons:list' for tutors
        else:
            return reverse_lazy('home')  # or 'progress:dashboard' for students


def register(request):
    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')
    else:
        form = RegistrationForm()
    return render(request, 'accounts/register.html', {'form': form})
@login_required
class LogoutView(LogoutView):
    # This determines where the user goes after logging out
    next_page = reverse_lazy('accounts:login')

    def dispatch(self, request, *args, **kwargs):
        # Adding a smooth feedback message
        messages.info(request, "You have been successfully logged out of the portal.")
        return super().dispatch(request, *args, **kwargs)


@login_required
def dashboard(request):
    if request.user.user_type == 'tutor':
        # Tutor dashboard: lessons created, etc.
        lessons = Lesson.objects.filter(tutor=request.user)
        return render(request, 'accounts/dashboard.html', {'lessons': lessons})
    else:
        # Student dashboard: sessions, progress
        sessions = Session.objects.filter(student=request.user)
        return render(request, 'accounts/dashboard.html', {'sessions': sessions})

@login_required
def profile(request):
    """Display user profile"""
    return render(request, 'accounts/profile.html', {'user': request.user})

class ProfileUpdateView(LoginRequiredMixin, UpdateView):
    model = User
    form_class = ProfileForm
    template_name = 'accounts/profile_edit.html'
    success_url = reverse_lazy('accounts:profile')

    def get_object(self, queryset=None):
        return self.request.user

    def form_valid(self, form):
        messages.success(self.request, 'Your Profile has been updated successfully!')
        return super().form_valid(form)


class HomeView(TemplateView):
    template_name = 'home/home.html'