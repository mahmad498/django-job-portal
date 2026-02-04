

from django import forms
from django.contrib.auth.models import User
from .models import StudentUser, Recruiter, job, JobSeekerProfile


class StudentUserForm(forms.ModelForm):
    class Meta:
        model = StudentUser
        fields = ['mobile', 'gender', 'image', 'first_name','second_name']

class UserRegisterForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput)

    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email', 'password']

class RecruiterUserForm(forms.ModelForm):
    class Meta:
        model = Recruiter
        fields = ['mobile', 'gender', 'image', 'company']

class RecruiterRegisterForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput)

    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email', 'password']


class JobForm(forms.ModelForm):
    class Meta:
        model = job
        exclude = ['recruiter', 'creationdate']

class ResumeUploadForm(forms.ModelForm):
    class Meta:
        model = JobSeekerProfile
        fields = ['resume']
