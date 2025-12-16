from django import forms
from .models import Session


class SessionNotesForm(forms.ModelForm):
    """Allow students to add notes during/after a session"""
    notes = forms.CharField(
        widget=forms.Textarea(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500',
            'placeholder': 'Add your learning notes here...',
            'rows': 4
        }),
        required=False,
        label='Session Notes'
    )

    class Meta:
        model = Session
        fields = ['notes']


class SessionGoalForm(forms.Form):
    """Set a learning goal when starting a session"""
    goal = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500',
            'placeholder': 'What do you want to learn today?'
        }),
        required=False,
        label='Learning Goal'
    )