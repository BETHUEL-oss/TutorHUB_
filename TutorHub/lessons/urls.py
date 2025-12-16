from django.urls import path
from .views import LessonListView, LessonDetailView, LessonCreateView, LessonUpdateView, LessonDeleteView
app_name = 'lessons'
urlpatterns = [
    path('', LessonListView.as_view(), name='list'),
    path('<int:pk>/', LessonDetailView.as_view(), name='detail'),
    path('create/', LessonCreateView.as_view(), name='create'),
    path('<int:pk>/update/', LessonUpdateView.as_view(), name='update'),
    path('<int:pk>/delete/', LessonDeleteView.as_view(), name='delete'),
]