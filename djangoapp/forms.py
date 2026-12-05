from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import Document


class SignupForm(UserCreationForm):
    email = forms.EmailField()

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']


class DocumentForm(forms.ModelForm):

    class Meta:
        model = Document
        fields = ['title', 'uploaded_file']

    def clean_uploaded_file(self):
        uploaded_file = self.cleaned_data.get('uploaded_file')

        if uploaded_file:
            allowed_extensions = ['.pdf', '.docx', '.txt']

            extension = uploaded_file.name.lower().rsplit('.', 1)

            if len(extension) != 2 or '.' + extension[-1] not in allowed_extensions:
                raise forms.ValidationError(
                    'Only PDF, DOCX and TXT files are allowed.'
                )

            if uploaded_file.size > 2 * 1024 * 1024:
                raise forms.ValidationError(
                    'File size must not exceed 2 MB.'
                )

        return uploaded_file