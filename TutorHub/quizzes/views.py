from django import forms
from django.shortcuts import render, get_object_or_404, redirect
from django.views.generic import ListView
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.urls import reverse_lazy
from .models import Quiz, Question
from .forms import QuizForm, QuestionForm, QuestionFormSet
from lessons.models import Lesson


class QuizListView(ListView):
    model = Quiz
    template_name = 'quizzes/quiz_list.html'
    context_object_name = 'quizzes'

    def get_queryset(self):
        if 'lesson_id' in self.kwargs:
            return Quiz.objects.filter(lesson_id=self.kwargs['lesson_id'])
        return Quiz.objects.all()


# Create Quiz with Multiple Questions using Formset
@login_required
def create_quiz(request, lesson_id):
    lesson = get_object_or_404(Lesson, pk=lesson_id)

    # Check if user is the tutor
    if request.user != lesson.tutor:
        messages.error(request, 'Only the lesson tutor can create quizzes.')
        return redirect('lessons:detail', pk=lesson_id)

    if request.method == 'POST':
        quiz_form = QuizForm(request.POST)

        if quiz_form.is_valid():
            quiz = quiz_form.save(commit=False)
            quiz.lesson = lesson
            quiz.save()

            # Create formset with the saved quiz
            formset = QuestionFormSet(request.POST, instance=quiz)

            if formset.is_valid():
                instances = formset.save()
                question_count = len(instances)
                messages.success(request,
                                 f'Quiz "{quiz.title}" created successfully with {question_count} question(s)!')
                return redirect('lessons:detail', pk=lesson_id)
            else:
                # If formset is invalid, delete the quiz and show errors
                quiz.delete()
                messages.error(request, 'Please correct the errors in the questions.')
        else:
            formset = QuestionFormSet(request.POST)
    else:
        quiz_form = QuizForm()
        formset = QuestionFormSet()

    return render(request, 'quizzes/quiz_create.html', {
        'quiz_form': quiz_form,
        'formset': formset,
        'lesson': lesson
    })


# Update Quiz and Questions using Formset
@login_required
def update_quiz(request, pk):
    quiz = get_object_or_404(Quiz, pk=pk)

    # Check if user is the tutor
    if request.user != quiz.lesson.tutor:
        messages.error(request, 'You do not have permission to edit this quiz.')
        return redirect('lessons:detail', pk=quiz.lesson.pk)

    if request.method == 'POST':
        quiz_form = QuizForm(request.POST, instance=quiz)
        formset = QuestionFormSet(request.POST, instance=quiz)

        if quiz_form.is_valid() and formset.is_valid():
            quiz_form.save()
            formset.save()
            messages.success(request, f'Quiz "{quiz.title}" updated successfully!')
            return redirect('lessons:detail', pk=quiz.lesson.pk)
    else:
        quiz_form = QuizForm(instance=quiz)
        formset = QuestionFormSet(instance=quiz)

    return render(request, 'quizzes/quiz_update.html', {
        'quiz_form': quiz_form,
        'formset': formset,
        'quiz': quiz,
        'lesson': quiz.lesson
    })


# Manage Quiz (view questions)
@login_required
def manage_quiz(request, quiz_id):
    quiz = get_object_or_404(Quiz, pk=quiz_id)
    questions = Question.objects.filter(quiz=quiz)

    # Check if user is the tutor
    if request.user != quiz.lesson.tutor:
        messages.error(request, 'You do not have permission to manage this quiz.')
        return redirect('lessons:detail', pk=quiz.lesson.pk)

    return render(request, 'quizzes/manage.html', {
        'quiz': quiz,
        'questions': questions
    })


# Take Quiz View (for students)
@login_required
def take_quiz(request, quiz_id):
    quiz = get_object_or_404(Quiz, pk=quiz_id)
    questions = Question.objects.filter(quiz=quiz)

    if not questions.exists():
        messages.warning(request, 'This quiz has no questions yet.')
        return redirect('lessons:detail', pk=quiz.lesson.pk)

    if request.method == 'POST':
        correct = 0
        total = questions.count()
        feedback = []

        for question in questions:
            user_answer = request.POST.get(f'answer_{question.pk}', '').strip()
            is_correct = user_answer.lower() == question.answer.lower()
            if is_correct:
                correct += 1
            feedback.append({
                'question': question,
                'user_answer': user_answer,
                'correct_answer': question.answer,
                'is_correct': is_correct
            })

        score = (correct / total * 100) if total > 0 else 0

        return render(request, 'quizzes/quizzes_results.html', {
            'quiz': quiz,
            'score': score,
            'correct': correct,
            'total': total,
            'feedback': feedback,
        })

    return render(request, 'quizzes/quizzes_take.html', {
        'quiz': quiz,
        'questions': questions
    })