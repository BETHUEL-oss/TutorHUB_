from django.urls import path
from . import views

app_name = 'progress'

urlpatterns = [
    path('dashboard/', views.ProgressDashboardView.as_view(), name='dashboard'),
    path('tutor-analytics/', views.TutorAnalyticsView.as_view(), name='tutor_analytics'),
    path('report/', views.ReportView.as_view(), name='report'),
]