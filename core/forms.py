# core/forms.py - полный код
from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from .models import *
from datetime import datetime, timedelta
from django.utils import timezone


class CustomLoginForm(AuthenticationForm):
    username = forms.CharField(
        label='Логин',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Введите логин'})
    )
    password = forms.CharField(
        label='Пароль',
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Введите пароль'})
    )


class UserRegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True)
    first_name = forms.CharField(required=True)
    last_name = forms.CharField(required=True)
    role = forms.ChoiceField(choices=User.ROLE_CHOICES)

    class Meta:
        model = User
        fields = ('username', 'email', 'first_name', 'last_name', 'role', 'password1', 'password2')


class GradeForm(forms.ModelForm):
    class Meta:
        model = Grade
        fields = ['student', 'subject', 'grade', 'date', 'lesson', 'comment']
        widgets = {
            'date': forms.DateInput(
                attrs={
                    'type': 'date',
                    'class': 'form-control',
                    'value': timezone.now().date().strftime('%Y-%m-%d')
                }
            ),
            'comment': forms.Textarea(
                attrs={'rows': 3, 'class': 'form-control', 'placeholder': 'Введите комментарий...'}),
            'grade': forms.Select(attrs={'class': 'form-control'}),
            'student': forms.Select(attrs={'class': 'form-control'}),
            'subject': forms.Select(attrs={'class': 'form-control'}),
            'lesson': forms.Select(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        teacher = kwargs.pop('teacher', None)
        super().__init__(*args, **kwargs)

        if teacher:
            # Ограничиваем выбор студентов только классами учителя
            teacher_classes = teacher.classes.all()
            self.fields['student'].queryset = Student.objects.filter(
                student_class__in=teacher_classes
            ).select_related('user').order_by('user__last_name', 'user__first_name')

            # Ограничиваем выбор предметов предметами учителя
            self.fields['subject'].queryset = teacher.subjects.all()

            # Ограничиваем выбор уроков уроками учителя
            self.fields['lesson'].queryset = Lesson.objects.filter(
                teacher=teacher
            ).select_related('subject', 'student_class').order_by('day', 'time_slot')

            # Настраиваем отображение уроков
            self.fields['lesson'].label_from_instance = lambda \
                obj: f"{obj.subject.name} - {obj.student_class} ({obj.get_day_display()} {obj.get_time_slot_display()})"

        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'
            if field.required:
                field.widget.attrs['required'] = 'required'

        # Устанавливаем сегодняшнюю дату по умолчанию
        if not self.instance.pk:  # Только для создания новой оценки
            self.fields['date'].initial = timezone.now().date()


class HomeworkForm(forms.ModelForm):
    class Meta:
        model = Homework
        fields = ['lesson', 'date_assigned', 'date_due', 'description']
        widgets = {
            'date_assigned': forms.DateInput(
                attrs={'type': 'date', 'class': 'form-control', 'value': timezone.now().date().strftime('%Y-%m-%d')}
            ),
            'date_due': forms.DateInput(
                attrs={'type': 'date', 'class': 'form-control',
                       'value': (timezone.now().date() + timedelta(days=1)).strftime('%Y-%m-%d')}
            ),
            'description': forms.Textarea(
                attrs={'rows': 4, 'class': 'form-control', 'placeholder': 'Подробно опишите домашнее задание...'}),
        }

    def __init__(self, *args, **kwargs):
        teacher = kwargs.pop('teacher', None)
        super().__init__(*args, **kwargs)

        if teacher:
            # Получаем уроки учителя с полезной информацией
            self.fields['lesson'].queryset = Lesson.objects.filter(
                teacher=teacher
            ).select_related('subject', 'student_class').order_by('day', 'time_slot')

            # Настраиваем виджет для урока
            self.fields['lesson'].widget.attrs.update({
                'class': 'form-select',
                'data-live-search': 'true'
            })

            # Настраиваем отображение уроков
            self.fields['lesson'].label_from_instance = lambda \
                obj: f"{obj.subject.name} - {obj.student_class} ({obj.get_day_display()} {obj.get_time_slot_display()})"

        for field_name, field in self.fields.items():
            field.widget.attrs['class'] = 'form-control'
            if field.required:
                field.widget.attrs['required'] = 'required'

        # Убираем пустой выбор для урока
        self.fields['lesson'].empty_label = "Выберите урок"


class HomeworkEditForm(forms.ModelForm):
    class Meta:
        model = Homework
        fields = ['description', 'date_due']
        widgets = {
            'date_due': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'description': forms.Textarea(attrs={'rows': 4, 'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'


# Добавьте эти формы в существующий forms.py

class HomeworkEditForm(forms.ModelForm):
    """Форма редактирования домашнего задания"""

    class Meta:
        model = Homework
        fields = ['description', 'date_due']
        widgets = {
            'date_due': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'description': forms.Textarea(attrs={'rows': 4, 'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'


class StudentFilterForm(forms.Form):
    """Форма фильтрации студентов для учителя"""
    class_field = forms.ModelChoiceField(
        queryset=Class.objects.none(),
        required=False,
        label='Класс',
        widget=forms.Select(attrs={'class': 'form-control'})
    )

    subject = forms.ModelChoiceField(
        queryset=Subject.objects.none(),
        required=False,
        label='Предмет',
        widget=forms.Select(attrs={'class': 'form-control'})
    )

    def __init__(self, *args, **kwargs):
        teacher = kwargs.pop('teacher', None)
        super().__init__(*args, **kwargs)

        if teacher:
            self.fields['class_field'].queryset = teacher.classes.all()
            self.fields['subject'].queryset = teacher.subjects.all()


class DateRangeForm(forms.Form):
    """Форма выбора диапазона дат"""
    start_date = forms.DateField(
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
        label='Начальная дата'
    )
    end_date = forms.DateField(
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
        label='Конечная дата'
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Устанавливаем даты по умолчанию (текущая неделя)
        today = timezone.now().date()
        monday = today - timedelta(days=today.weekday())
        friday = monday + timedelta(days=4)

        self.fields['start_date'].initial = monday
        self.fields['end_date'].initial = friday