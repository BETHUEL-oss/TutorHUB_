from django.urls import path
from . import views

app_name = 'session'

urlpatterns = [
    path('', views.SessionListView.as_view(), name='list'),
    path('create/<int:lesson_id>/', views.create_session, name='create'),
    path('<int:pk>/', views.session_detail, name='detail'),
    path('<int:pk>/complete/', views.SessionCompleteView.as_view(), name='complete'),
]