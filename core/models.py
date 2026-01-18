from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator, MaxValueValidator


class User(AbstractUser):
    ROLE_CHOICES = (
        ('student', 'Ученик'),
        ('teacher', 'Учитель'),
        ('parent', 'Родитель'),
        ('admin', 'Администратор'),
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='student')
    phone = models.CharField(max_length=20, blank=True)
    address = models.TextField(blank=True)
    birth_date = models.DateField(null=True, blank=True)

    def get_role_display(self):
        """Получить отображаемое название роли"""
        role_dict = dict(self.ROLE_CHOICES)
        return role_dict.get(self.role, self.role)

    @property
    def is_student(self):
        return self.role == 'student'

    @property
    def is_teacher(self):
        return self.role == 'teacher'

    @property
    def is_parent(self):
        return self.role == 'parent'

class Specialization(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField()

    def __str__(self):
        return self.name


class Class(models.Model):
    GRADE_CHOICES = (
        (1, '1 класс'),
        (2, '2 класс'),
        (3, '3 класс'),
    )
    grade = models.IntegerField(choices=GRADE_CHOICES)
    letter = models.CharField(max_length=1)  # A, B, C
    specialization = models.ForeignKey(Specialization, on_delete=models.SET_NULL, null=True)
    class_teacher = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, limit_choices_to={'role': 'teacher'})

    class Meta:
        unique_together = ['grade', 'letter']

    def __str__(self):
        return f'{self.grade}{self.letter}'


    @property
    def full_name(self):
        return f'{self.grade}{self.letter}'


    def get_students_count(self):
        return self.students.count()


class Subject(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name


class Student(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='student_profile')
    student_class = models.ForeignKey(Class, on_delete=models.SET_NULL, null=True, related_name='students')
    parent = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True,
                               limit_choices_to={'role': 'parent'}, related_name='children')

    def get_average_grade_by_subject(self, subject):
        grades = self.grades.filter(subject=subject)
        if grades.exists():
            return grades.aggregate(Avg('grade'))['grade__avg']
        return None

    def get_recent_homework(self, days=7):
        from datetime import timedelta
        from django.utils import timezone
        date_threshold = timezone.now().date() - timedelta(days=days)
        return DiaryEntry.objects.filter(
            student=self,
            date__gte=date_threshold,
            homework__isnull=False
        ).select_related('homework', 'lesson')
    def __str__(self):
        return f'{self.user.get_full_name()} ({self.student_class})'


class Teacher(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='teacher_profile')
    subjects = models.ManyToManyField(Subject)
    classes = models.ManyToManyField(Class, related_name='teachers', blank=True)

    def __str__(self):
        return self.user.get_full_name()


class Lesson(models.Model):
    DAY_CHOICES = (
        ('mon', 'Понедельник'),
        ('tue', 'Вторник'),
        ('wed', 'Среда'),
        ('thu', 'Чтение'),
        ('fri', 'Пятница'),
        ('sat', 'Суббота'),
    )
    TIME_CHOICES = (
        (1, '08:00-08:45'),
        (2, '09:00-09:45'),
        (3, '10:00-10:45'),
        (4, '11:00-11:45'),
        (5, '12:00-12:45'),
        (6, '13:00-13:45'),
    )

    @property
    def time_display(self):
        return dict(self.TIME_CHOICES).get(self.time_slot, '')

    @property
    def day_display(self):
        return dict(self.DAY_CHOICES).get(self.day, '')
    student_class = models.ForeignKey(Class, on_delete=models.CASCADE, related_name='lessons')
    day = models.CharField(max_length=3, choices=DAY_CHOICES)
    time_slot = models.IntegerField(choices=TIME_CHOICES)
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    teacher = models.ForeignKey(Teacher, on_delete=models.CASCADE)
    room = models.CharField(max_length=10, blank=True)

    class Meta:
        unique_together = ['student_class', 'day', 'time_slot']
        ordering = ['day', 'time_slot']

    def __str__(self):
        return f'{self.student_class} - {self.get_day_display()} {self.get_time_slot_display()}'


class Grade(models.Model):
    GRADE_CHOICES = (
        (2, '2'),
        (3, '3'),
        (4, '4'),
        (5, '5'),
    )

    @property
    def grade_display(self):
        return dict(self.GRADE_CHOICES).get(self.grade, '')
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='grades')
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    grade = models.IntegerField(choices=GRADE_CHOICES)
    date = models.DateField()
    lesson = models.ForeignKey(Lesson, on_delete=models.SET_NULL, null=True, blank=True)
    teacher = models.ForeignKey(Teacher, on_delete=models.SET_NULL, null=True)
    comment = models.TextField(blank=True)

    class Meta:
        ordering = ['-date']


class Homework(models.Model):
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name='homeworks')
    date_assigned = models.DateField()
    date_due = models.DateField()
    description = models.TextField()
    teacher = models.ForeignKey(Teacher, on_delete=models.CASCADE)

    class Meta:
        ordering = ['date_due']


class DiaryEntry(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='diary_entries')
    date = models.DateField()
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE)
    homework = models.ForeignKey(Homework, on_delete=models.SET_NULL, null=True, blank=True)
    grade = models.ForeignKey(Grade, on_delete=models.SET_NULL, null=True, blank=True)

    class Meta:
        unique_together = ['student', 'date', 'lesson']