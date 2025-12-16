from django.urls import path
from . import views

app_name = 'quizzes'

urlpatterns = [
    path('create/<int:lesson_id>/', views.create_quiz, name='create'),  # Changed to function view
    path('<int:pk>/update/', views.update_quiz, name='update'),  # Changed to function view
    path('<int:quiz_id>/manage/', views.manage_quiz, name='manage'),
    path('<int:quiz_id>/take/', views.take_quiz, name='take'),
]