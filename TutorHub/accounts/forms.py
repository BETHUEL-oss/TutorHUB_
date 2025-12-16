from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Submit, Field

class RegistrationForm(UserCreationForm):
    user_type = forms.ChoiceField(choices=User.USER_TYPE_CHOICES)
    email = forms.EmailField()

    class Meta:
        model = User
        fields = ('username', 'email', 'first_name', 'last_name', 'password1', 'password2', 'user_type', 'bio')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'


class ProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ('bio', 'profile_picture')
        widgets = {
            'first_name': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 bg-slate-700 text-white border border-slate-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-yellow-500 focus:border-transparent',
                'placeholder': 'First Name'
            }),
            'last_name': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 bg-slate-700 text-white border border-slate-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-yellow-500 focus:border-transparent',
                'placeholder': 'Last Name'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'w-full px-4 py-3 bg-slate-700 text-white border border-slate-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-yellow-500 focus:border-transparent',
                'placeholder': 'Email Address'
            }),
            'bio': forms.Textarea(attrs={
                'class': 'w-full px-4 py-3 bg-slate-700 text-white border border-slate-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-yellow-500 focus:border-transparent',
                'placeholder': 'Tell us about yourself...',
                'rows': 5
            }),
            'profile_picture': forms.FileInput(attrs={
                'class': 'hidden',
                'id': 'profile-picture-input',
                'accept': 'image/*'
            }),
        }
        labels = {
            'first_name': 'FIRST NAME',
            'last_name': 'LAST NAME',
            'email': 'EMAIL',
            'bio': 'BIO',
            'profile_picture': 'PROFILE PICTURE'
        }
