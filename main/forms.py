from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
import re

from django.core.validators import RegexValidator

from .models import Application, Category



class CustomUserCreationForm(UserCreationForm):
    full_name = forms.CharField(
        max_length=100,
        label='ФИО',
        validators=[RegexValidator(r'^[а-яА-ЯёЁ\s-]+$', 'Только кириллические буквы, дефис и пробелы')]
    )
    email = forms.EmailField(label='Email')
    confirm_password = forms.CharField(widget=forms.PasswordInput, label='Повтор пароля')
    agree_to_terms = forms.BooleanField(label='Согласие на обработку персональных данных')

    class Meta:
        model = User
        fields = ['full_name', 'username', 'email', 'password1', 'password2', 'confirm_password', 'agree_to_terms']

    def clean_username(self):
        username = self.cleaned_data['username']
        if not re.match(r'^[a-zA-Z-]+$', username):
            raise ValidationError('Логин должен содержать только латинские буквы и дефис')
        return username

    def clean(self):
        cleaned_data = super().clean()
        password1 = cleaned_data.get('password1')
        password2 = cleaned_data.get('confirm_password')

        if password1 and password2 and password1 != password2:
            raise ValidationError({'confirm_password': 'Пароли не совпадают'})

        return cleaned_data


class ApplicationForm(forms.ModelForm):
    class Meta:
        model = Application
        fields = ['title', 'description', 'category', 'photo']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
        }

    def clean_photo(self):
        photo = self.cleaned_data.get('photo')
        if photo:
            if photo.size > 2 * 1024 * 1024:  # 2MB
                raise ValidationError('Размер файла не должен превышать 2MB')
        return photo


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ['name']


class ApplicationStatusForm(forms.ModelForm):
    class Meta:
        model = Application
        fields = ['status', 'design_image', 'comment']
        widgets = {
            'comment': forms.Textarea(attrs={'rows': 3}),
        }

    def clean(self):
        cleaned_data = super().clean()
        status = cleaned_data.get('status')
        design_image = cleaned_data.get('design_image')
        comment = cleaned_data.get('comment')

        if status == 'completed' and not design_image:
            raise ValidationError({'design_image': 'Для статуса "Выполнено" необходимо прикрепить изображение дизайна'})

        if status == 'in_progress' and not comment:
            raise ValidationError({'comment': 'Для статуса "Принято в работу" необходим комментарий'})

        return cleaned_data