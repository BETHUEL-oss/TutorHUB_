from django.urls import path
from .views import ProgressDashboardView
from . import views
app_name = 'progress'
urlpatterns = [
    path('dashboard/', ProgressDashboardView.as_view(), name='dashboard'),
    path('report/', views.ReportView.as_view(), name='report'),
    # Add report or other views if expanded
]