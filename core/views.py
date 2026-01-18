from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.db.models import Q, Avg, Count
from django.utils import timezone
from datetime import date, timedelta
from .forms import CustomLoginForm
from .models import *
from .forms import *
from .decorators import *
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.db.models import Q, Avg, Count, Sum
from datetime import datetime, timedelta


@login_required
def dashboard(request):
    user = request.user
    today = timezone.now().date()
    current_date = timezone.now()

    context = {
        'user': user,
        'today': today,
        'current_date': current_date,
    }

    try:
        if user.role == 'student':
            student = get_object_or_404(Student, user=user)

            grades = Grade.objects.filter(student=student)
            avg_grade = grades.aggregate(Avg('grade'))['grade__avg']
            grades_count = grades.count()

            start_of_week = today - timedelta(days=today.weekday())
            homework_count = DiaryEntry.objects.filter(
                student=student,
                date__gte=start_of_week,
                homework__isnull=False
            ).count()

            attendance = 95

            today_day_code = today.strftime('%a').lower()[:3]
            today_lessons = Lesson.objects.filter(
                student_class=student.student_class,
                day=today_day_code
            ).count()

            homework_today = DiaryEntry.objects.filter(
                student=student,
                date=today,
                homework__isnull=False
            ).count()

            next_lesson_time = "14:00"

            recent_activities = [
                {'type': 'grade', 'title': 'Новая оценка по Математике', 'time': '10:30'},
                {'type': 'homework', 'title': 'Задано ДЗ по Русскому языку', 'time': 'Вчера'},
                {'type': 'attendance', 'title': 'Отметка о посещении', 'time': '2 дня назад'},
            ]

            context.update({
                'student': student,
                'avg_grade': round(avg_grade, 2) if avg_grade else None,
                'grades_count': grades_count,
                'homework_count': homework_count,
                'attendance': attendance,
                'today_lessons_count': today_lessons,
                'homework_today': homework_today,
                'next_lesson_time': next_lesson_time,
                'recent_activities': recent_activities,
            })

        elif user.role == 'teacher':
            teacher = get_object_or_404(Teacher, user=user)

            classes_count = teacher.classes.count()
            students_count = Student.objects.filter(
                student_class__in=teacher.classes.all()
            ).count()

            today_day_code = today.strftime('%a').lower()[:3]
            lessons_today = Lesson.objects.filter(
                teacher=teacher,
                day=today_day_code
            ).count()

            homework_to_check = Homework.objects.filter(
                teacher=teacher,
                date_due__gte=today
            ).count()

            grades_to_add = 0

            meetings_today = 0

            recent_activities = [
                {'type': 'grade', 'title': 'Выставлена оценка ученику', 'time': '11:45'},
                {'type': 'homework', 'title': 'Добавлено новое ДЗ', 'time': 'Вчера'},
                {'type': 'message', 'title': 'Сообщение от родителя', 'time': '2 дня назад'},
            ]

            context.update({
                'teacher': teacher,
                'classes_count': classes_count,
                'students_count': students_count,
                'lessons_today': lessons_today,
                'homework_to_check': homework_to_check,
                'grades_to_add': grades_to_add,
                'meetings_today': meetings_today,
                'recent_activities': recent_activities,
            })

        elif user.role == 'parent':
            children = Student.objects.filter(parent=user)
            children_count = children.count()

            new_grades = Grade.objects.filter(
                student__parent=user,
                date=today
            ).count()

            homework_due = DiaryEntry.objects.filter(
                student__parent=user,
                homework__date_due=today
            ).count()

            messages_count = 0

            children_at_school = children_count

            new_grades_today = new_grades

            homework_due_today = homework_due

            recent_activities = [
                {'type': 'grade', 'title': 'Новая оценка у ребенка', 'time': 'Сегодня'},
                {'type': 'homework', 'title': 'Задано новое ДЗ', 'time': 'Вчера'},
                {'type': 'attendance', 'title': 'Отметка о посещении', 'time': 'Неделю назад'},
            ]

            context.update({
                'children': children,
                'children_count': children_count,
                'new_grades': new_grades,
                'homework_due': homework_due,
                'messages_count': messages_count,
                'children_at_school': children_at_school,
                'new_grades_today': new_grades_today,
                'homework_due_today': homework_due_today,
                'recent_activities': recent_activities,
            })

    except Exception as e:
        messages.error(request, f'Ошибка при загрузке данных: {str(e)}')

    return render(request, 'core/dashboard.html', context)


def get_day_code_from_name(day_name):
    day_map = {
        'Понедельник': 'mon',
        'Вторник': 'tue',
        'Среда': 'wed',
        'Четверг': 'thu',
        'Пятница': 'fri',
        'Суббота': 'sat'
    }
    return day_map.get(day_name, 'mon')


@login_required
@student_required
def student_diary(request):
    student = get_object_or_404(Student, user=request.user)
    today = timezone.now().date()

    monday = today - timedelta(days=today.weekday())
    week_dates = [monday + timedelta(days=i) for i in range(5)]

    days = ['Понедельник', 'Вторник', 'Среда', 'Четверг', 'Пятница']

    week_schedule = {}

    for i, day_date in enumerate(week_dates):
        day_name = days[i]
        day_code = get_day_code_from_name(day_name)

        lessons = Lesson.objects.filter(
            student_class=student.student_class,
            day=day_code
        ).select_related('subject', 'teacher__user').order_by('time_slot')

        diary_entries = []

        for lesson in lessons:
            homeworks_for_lesson = Homework.objects.filter(
                lesson=lesson
            ).select_related('teacher__user').order_by('date_due')

            grade = Grade.objects.filter(
                student=student,
                lesson=lesson
            ).first()

            diary_entry = DiaryEntry.objects.filter(
                student=student,
                lesson=lesson
            ).select_related('homework', 'grade').first()

            entry_data = {
                'lesson': lesson,
                'diary_entry': diary_entry,
                'homeworks': homeworks_for_lesson,
                'grade': grade,
                'has_homework': homeworks_for_lesson.exists(),
                'has_grade': bool(grade),
            }

            diary_entries.append(entry_data)

        week_schedule[day_name] = {
            'date': day_date,
            'entries': diary_entries,
            'has_homework': any(entry['has_homework'] for entry in diary_entries),
            'has_grades': any(entry['has_grade'] for entry in diary_entries),
        }

    all_homeworks = Homework.objects.filter(
        lesson__student_class=student.student_class
    ).select_related('lesson__subject', 'teacher__user').order_by('date_due')

    expired_count = sum(1 for hw in all_homeworks if hw.date_due < today)
    due_today_count = sum(1 for hw in all_homeworks if hw.date_due == today)
    total_homeworks = all_homeworks.count()

    context = {
        'student': student,
        'week_schedule': week_schedule,
        'week_dates': week_dates,
        'today': today,
        'all_homeworks': all_homeworks,
        'total_homeworks': total_homeworks,
        'expired_count': expired_count,
        'due_today_count': due_today_count,
    }

    return render(request, 'core/student/diary_debug.html', context)


@login_required
@student_required
def check_homeworks(request):
    student = get_object_or_404(Student, user=request.user)

    context = {
        'student': student,

        'class_homeworks': Homework.objects.filter(
            lesson__student_class=student.student_class
        ).select_related('lesson__subject', 'teacher__user'),

        'diary_entries': DiaryEntry.objects.filter(
            student=student
        ).select_related('homework', 'lesson__subject'),

        'lessons': Lesson.objects.filter(
            student_class=student.student_class
        ).select_related('subject', 'teacher__user'),
    }

    return render(request, 'core/student/check_homeworks.html', context)

@login_required
@student_required
def student_grades(request):
    student = get_object_or_404(Student, user=request.user)
    subject_id = request.GET.get('subject')

    subjects = Subject.objects.filter(
        lesson__student_class=student.student_class
    ).distinct()

    grades = Grade.objects.filter(student=student).select_related('subject', 'teacher__user')

    if subject_id:
        grades = grades.filter(subject_id=subject_id)
        selected_subject = Subject.objects.get(id=subject_id)
    else:
        selected_subject = None

    subject_stats = []
    for subject in subjects:
        subject_grades = grades.filter(subject=subject)
        avg_grade = subject_grades.aggregate(Avg('grade'))['grade__avg']

        subject_colors = {
            'Математика': {'color': '#e74a3b', 'color2': '#f6c23e'},
            'Русский язык': {'color': '#4e73df', 'color2': '#224abe'},
            'Чтение': {'color': '#1cc88a', 'color2': '#13855c'},
            'Окружающий мир': {'color': '#36b9cc', 'color2': '#258391'},
            'Физкультура': {'color': '#f6c23e', 'color2': '#dda20a'},
            'Рисование': {'color': '#e83e8c', 'color2': '#d71a72'},
            'Музыка': {'color': '#6f42c1', 'color2': '#4e2d8c'},
        }

        subject_stats.append({
            'subject': subject,
            'grades': subject_grades,
            'average': round(avg_grade, 2) if avg_grade else None,
            'color': subject_colors.get(subject.name, {}).get('color', '#4e73df'),
            'color2': subject_colors.get(subject.name, {}).get('color2', '#667eea'),
        })

    context = {
        'student': student,
        'subject_stats': subject_stats,
        'subjects': subjects,
        'selected_subject': selected_subject,
        'selected_subject_id': subject_id,
    }

    return render(request, 'core/student/grades.html', context)


@login_required
def schedule_view(request):
    user = request.user

    if user.role == 'student':
        return redirect('student_schedule')
    elif user.role == 'teacher':
        return redirect('teacher_schedule')
    elif user.role == 'parent':
        return redirect('parent_children')

    return redirect('dashboard')


@login_required
@student_required
def student_schedule(request):
    student = get_object_or_404(Student, user=request.user)

    lessons = Lesson.objects.filter(
        student_class=student.student_class
    ).select_related('subject', 'teacher__user', 'student_class').order_by('day', 'time_slot')

    day_codes = ['mon', 'tue', 'wed', 'thu', 'fri']
    day_names = ['Понедельник', 'Вторник', 'Среда', 'Четверг', 'Пятница']

    day_mapping = dict(zip(day_codes, day_names))

    schedule = {}
    for day_code in day_codes:
        schedule[day_code] = {}
        for time_slot in range(1, 7):
            schedule[day_code][time_slot] = None

    for lesson in lessons:
        if lesson.day in schedule and lesson.time_slot in schedule[lesson.day]:
            schedule[lesson.day][lesson.time_slot] = lesson

    time_slots = [
        {'number': 1, 'time': '08:00-08:45'},
        {'number': 2, 'time': '09:00-09:45'},
        {'number': 3, 'time': '10:00-10:45'},
        {'number': 4, 'time': '11:00-11:45'},
        {'number': 5, 'time': '12:00-12:45'},
        {'number': 6, 'time': '13:00-13:45'},
    ]

    teachers = Teacher.objects.filter(classes=student.student_class).select_related('user').distinct()

    today = timezone.now().date()
    today_day_code = today.strftime('%a').lower()[:3]
    today_day_name = day_mapping.get(today_day_code, '')

    context = {
        'student': student,
        'schedule': schedule,
        'day_codes': day_codes,
        'day_names': day_names,
        'day_mapping': day_mapping,
        'time_slots': time_slots,
        'teachers': teachers,
        'today': today,
        'today_day': today_day_name,
        'today_day_code': today_day_code,
    }

    return render(request, 'core/student/schedule.html', context)


@login_required
@student_required
def student_grades(request):
    student = get_object_or_404(Student, user=request.user)
    subject_id = request.GET.get('subject')

    try:
        lessons = Lesson.objects.filter(student_class=student.student_class)
        subject_ids = lessons.values_list('subject_id', flat=True).distinct()
        subjects = Subject.objects.filter(id__in=subject_ids)

        if not subjects.exists():
            subjects = Subject.objects.all()

        grades = Grade.objects.filter(student=student).select_related('subject', 'teacher__user')

        if subject_id:
            grades = grades.filter(subject_id=subject_id)
            selected_subject = get_object_or_404(Subject, id=subject_id)
        else:
            selected_subject = None

        subject_stats = []
        for subject in subjects:
            subject_grades = grades.filter(subject=subject).order_by('-date')

            avg_result = subject_grades.aggregate(Avg('grade'))
            avg_grade = avg_result['grade__avg']

            if avg_grade:
                percentage = (avg_grade / 5.0) * 100
            else:
                percentage = 0

            subject_colors = {
                'Математика': {'color': '#e74a3b', 'color2': '#f6c23e'},
                'Русский язык': {'color': '#4e73df', 'color2': '#224abe'},
                'Чтение': {'color': '#1cc88a', 'color2': '#13855c'},
                'Окружающий мир': {'color': '#36b9cc', 'color2': '#258391'},
                'Физкультура': {'color': '#f6c23e', 'color2': '#dda20a'},
                'Рисование': {'color': '#e83e8c', 'color2': '#d71a72'},
                'Музыка': {'color': '#6f42c1', 'color2': '#4e2d8c'},
            }

            teacher_name = "Учитель"
            lesson_with_teacher = lessons.filter(subject=subject).exclude(teacher__isnull=True).first()
            if lesson_with_teacher and lesson_with_teacher.teacher:
                teacher_name = lesson_with_teacher.teacher.user.get_full_name()

            subject_stats.append({
                'subject': subject,
                'grades': list(subject_grades),
                'grades_count': subject_grades.count(),
                'average': round(avg_grade, 2) if avg_grade else None,
                'percentage': round(percentage, 1),
                'color': subject_colors.get(subject.name, {}).get('color', '#4e73df'),
                'color2': subject_colors.get(subject.name, {}).get('color2', '#667eea'),
                'teacher_name': teacher_name,
            })

        subject_stats.sort(key=lambda x: x['average'] or 0, reverse=True)

        all_grades = Grade.objects.filter(student=student)
        total_grades = all_grades.count()
        avg_all = all_grades.aggregate(Avg('grade'))['grade__avg'] or 0
        excellent_grades = all_grades.filter(grade=5).count()

        context = {
            'student': student,
            'subject_stats': subject_stats,
            'subjects': subjects,
            'selected_subject': selected_subject,
            'selected_subject_id': subject_id,
            'total_grades': total_grades,
            'avg_all': round(avg_all, 2),
            'excellent_grades': excellent_grades,
            'progress': round((avg_all - 3.5) * 10, 1) if avg_all > 3.5 else 0,
        }

    except Exception as e:
        messages.error(request, f'Ошибка при загрузке оценок: {str(e)}')
        context = {
            'student': student,
            'subject_stats': [],
            'subjects': [],
            'total_grades': 0,
            'avg_all': 0,
            'excellent_grades': 0,
            'progress': 0,
        }

    return render(request, 'core/student/grades.html', context)


@login_required
@teacher_required
def teacher_gradebook(request):
    teacher = get_object_or_404(Teacher, user=request.user)
    class_id = request.GET.get('class')
    subject_id = request.GET.get('subject')

    classes = teacher.classes.all()

    subjects = teacher.subjects.all()

    selected_class = None
    selected_subject = None
    students = Student.objects.none()
    grades = Grade.objects.none()

    if class_id and subject_id:
        selected_class = get_object_or_404(Class, id=class_id)
        selected_subject = get_object_or_404(Subject, id=subject_id)

        students = Student.objects.filter(student_class=selected_class)

        grades = Grade.objects.filter(
            subject=selected_subject,
            student__in=students,
            teacher=teacher
        ).select_related('student', 'lesson')

    context = {
        'teacher': teacher,
        'classes': classes,
        'subjects': subjects,
        'selected_class': selected_class,
        'selected_subject': selected_subject,
        'students': students,
        'grades': grades,
    }

    return render(request, 'core/teacher/gradebook.html', context)


@login_required
@teacher_required
def edit_grade(request, grade_id=None):
    teacher = get_object_or_404(Teacher, user=request.user)

    if grade_id:
        grade = get_object_or_404(Grade, id=grade_id, teacher=teacher)
    else:
        grade = None

    if request.method == 'POST':
        form = GradeForm(request.POST, instance=grade, teacher=teacher)
        if form.is_valid():
            new_grade = form.save(commit=False)
            if not grade_id:
                new_grade.teacher = teacher
            new_grade.save()

            DiaryEntry.objects.update_or_create(
                student=new_grade.student,
                date=new_grade.date,
                lesson=form.cleaned_data.get('lesson'),
                defaults={'grade': new_grade}
            )

            messages.success(request, 'Оценка успешно сохранена!')
            return redirect('teacher_gradebook')
    else:
        form = GradeForm(instance=grade, teacher=teacher)

    context = {
        'form': form,
        'grade': grade,
        'teacher': teacher,
    }

    return render(request, 'core/teacher/edit_grade.html', context)


@login_required
@teacher_required
def delete_grade(request, grade_id):
    teacher = get_object_or_404(Teacher, user=request.user)
    grade = get_object_or_404(Grade, id=grade_id, teacher=teacher)

    if request.method == 'POST':
        grade.delete()
        messages.success(request, 'Оценка успешно удалена!')
        return redirect('teacher_gradebook')

    return render(request, 'core/teacher/delete_grade.html', {'grade': grade})


@login_required
@teacher_required
def edit_homework(request, homework_id):
    teacher = get_object_or_404(Teacher, user=request.user)
    homework = get_object_or_404(Homework, id=homework_id, teacher=teacher)

    if request.method == 'POST':
        form = HomeworkEditForm(request.POST, instance=homework)
        if form.is_valid():
            form.save()
            messages.success(request, 'Домашнее задание обновлено!')
            return redirect('homework_management')
    else:
        form = HomeworkEditForm(instance=homework)

    context = {
        'form': form,
        'homework': homework,
        'teacher': teacher,
    }

    return render(request, 'core/teacher/edit_homework.html', context)


@login_required
@teacher_required
def delete_homework(request, homework_id):
    teacher = get_object_or_404(Teacher, user=request.user)
    homework = get_object_or_404(Homework, id=homework_id, teacher=teacher)

    if request.method == 'POST':
        homework.delete()
        messages.success(request, 'Домашнее задание удалено!')
        return redirect('homework_management')

    context = {
        'homework': homework,
        'teacher': teacher,
    }

    return render(request, 'core/teacher/delete_homework.html', context)


@login_required
@teacher_required
def teacher_schedule(request):
    teacher = get_object_or_404(Teacher, user=request.user)

    lessons = Lesson.objects.filter(
        teacher=teacher
    ).select_related('subject', 'student_class').order_by('day', 'time_slot')

    day_codes = ['mon', 'tue', 'wed', 'thu', 'fri']
    day_names = ['Понедельник', 'Вторник', 'Среда', 'Четверг', 'Пятница']

    day_mapping = dict(zip(day_codes, day_names))

    schedule_by_day = {}
    for day_name in day_names:
        schedule_by_day[day_name] = []

    for lesson in lessons:
        day_name = day_mapping.get(lesson.day, '')
        if day_name in schedule_by_day:
            schedule_by_day[day_name].append(lesson)

    today = timezone.now().date()
    today_day_code = today.strftime('%a').lower()[:3]
    today_day_name = day_mapping.get(today_day_code, '')

    for day_name, day_lessons in schedule_by_day.items():
        for lesson in day_lessons:
            lesson.has_homework = Homework.objects.filter(
                lesson=lesson,
                date_assigned=today
            ).exists()

            lesson.has_grades = Grade.objects.filter(
                lesson=lesson,
                date=today,
                teacher=teacher
            ).exists()

            current_time = timezone.now()
            lesson_time = lesson.get_time_slot_display()
            lesson.is_current = (day_name == today_day_name and
                                 check_if_current_lesson(lesson_time))

    total_lessons = lessons.count()
    classes_count = teacher.classes.count()
    subjects_count = teacher.subjects.count()

    today_lessons = lessons.filter(day=today_day_code)
    today_lessons_count = today_lessons.count()
    today_lessons_text = f"{today_lessons_count} уроков"

    teacher_classes = teacher.classes.all()

    context = {
        'teacher': teacher,
        'schedule_by_day': schedule_by_day,
        'day_names': day_names,
        'total_lessons': total_lessons,
        'classes_count': classes_count,
        'subjects_count': subjects_count,
        'today_lessons': today_lessons,
        'today_lessons_count': today_lessons_count,
        'today_lessons_text': today_lessons_text,
        'today_day': today_day_name,
        'teacher_classes': teacher_classes,
        'today': today,
    }

    return render(request, 'core/teacher/schedule.html', context)


def check_if_current_lesson(lesson_time):
    try:
        if '-' in lesson_time:
            time_parts = lesson_time.split('-')
            if len(time_parts) == 2:
                start_time = time_parts[0].strip()
                end_time = time_parts[1].strip()

                def time_to_minutes(time_str):
                    try:
                        hours, minutes = map(int, time_str.split(':'))
                        return hours * 60 + minutes
                    except:
                        return 0

                start_minutes = time_to_minutes(start_time)
                end_minutes = time_to_minutes(end_time)

                if start_minutes > 0 and end_minutes > 0:
                    now = timezone.now()
                    current_minutes = now.hour * 60 + now.minute

                    return start_minutes <= current_minutes <= end_minutes
    except Exception as e:
        print(f"Ошибка при проверке времени урока: {e}")

    return False


@login_required
@parent_required
def parent_schedule(request, student_id=None):
    parent = request.user

    if student_id:
        child = get_object_or_404(Student, id=student_id, parent=parent)
    else:
        children = Student.objects.filter(parent=parent)
        if children.exists():
            child = children.first()
            return redirect('parent_schedule', student_id=child.id)
        else:
            messages.error(request, 'У вас нет привязанных детей')
            return redirect('parent_children')

    schedule = Lesson.objects.filter(
        student_class=child.student_class
    ).select_related('subject', 'teacher__user', 'student_class').order_by('day', 'time_slot')

    schedule_by_day = {}
    day_names = ['Понедельник', 'Вторник', 'Среда', 'Четверг', 'Пятница', 'Суббота']

    for day_name in day_names:
        schedule_by_day[day_name] = []

    for lesson in schedule:
        day_name = lesson.get_day_display()
        if day_name in schedule_by_day:
            lesson.is_current = False
            lesson.has_homework = Homework.objects.filter(
                lesson=lesson,
                date_due__gte=timezone.now().date()
            ).exists()

            schedule_by_day[day_name].append(lesson)

    today = timezone.now().date()
    today_day = today.strftime('%A')

    day_translation = {
        'Monday': 'Понедельник',
        'Tuesday': 'Вторник',
        'Wednesday': 'Среда',
        'Thursday': 'Четверг',
        'Friday': 'Пятница',
        'Saturday': 'Суббота',
        'Sunday': 'Воскресенье'
    }
    today_day = day_translation.get(today_day, 'Понедельник')

    teachers = Teacher.objects.filter(
        classes=child.student_class
    ).distinct().select_related('user')

    context = {
        'parent': parent,
        'child': child,
        'children': Student.objects.filter(parent=parent),
        'schedule_by_day': schedule_by_day,
        'days': day_names,
        'total_lessons': schedule.count(),
        'today': today,
        'today_day': today_day,
        'teachers': teachers,
    }

    return render(request, 'core/parent/schedule.html', context)


def custom_login(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = CustomLoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)

            return redirect('dashboard')
    else:
        form = CustomLoginForm()

    return render(request, 'core/login.html', {'form': form})


def custom_logout(request):
    logout(request)
    return redirect('login')


@login_required
@teacher_required
def homework_management(request):
    teacher = get_object_or_404(Teacher, user=request.user)
    lesson_id = request.GET.get('lesson')

    lessons = Lesson.objects.filter(
        teacher=teacher
    ).select_related('student_class', 'subject').order_by('day', 'time_slot')

    homeworks = Homework.objects.filter(teacher=teacher).select_related(
        'lesson', 'lesson__subject', 'lesson__student_class'
    ).order_by('-date_due')

    if lesson_id:
        try:
            selected_lesson = lessons.get(id=lesson_id)
            homeworks = homeworks.filter(lesson=selected_lesson)
        except Lesson.DoesNotExist:
            selected_lesson = None
            messages.error(request, 'Урок не найден')
    else:
        selected_lesson = None

    if request.method == 'POST':
        form = HomeworkForm(request.POST, teacher=teacher)
        if form.is_valid():
            homework = form.save(commit=False)
            homework.teacher = teacher
            homework.save()

            student_class = homework.lesson.student_class
            students = Student.objects.filter(student_class=student_class)

            created_count = 0
            for student in students:
                existing_entry = DiaryEntry.objects.filter(
                    student=student,
                    date=homework.date_assigned,
                    lesson=homework.lesson
                ).first()

                if existing_entry:
                    existing_entry.homework = homework
                    existing_entry.save()
                    created_count += 1
                else:
                    DiaryEntry.objects.create(
                        student=student,
                        date=homework.date_assigned,
                        lesson=homework.lesson,
                        homework=homework
                    )
                    created_count += 1

            messages.success(request,
                             f'✅ Домашнее задание успешно добавлено!<br>'
                             f'<strong>Предмет:</strong> {homework.lesson.subject.name}<br>'
                             f'<strong>Задание:</strong> {homework.description[:50]}...<br>'
                             f'<strong>Срок сдачи:</strong> {homework.date_due.strftime("%d.%m.%Y")}<br>'
                             f'<strong>Для класса:</strong> {homework.lesson.student_class}<br>'
                             f'<strong>Добавлено в дневники:</strong> {created_count} учеников')

            return redirect(f'{request.path}?lesson={homework.lesson.id}')
        else:
            messages.error(request, 'Пожалуйста, исправьте ошибки в форме')
    else:
        initial_data = {}
        if selected_lesson:
            initial_data['lesson'] = selected_lesson

        form = HomeworkForm(teacher=teacher, initial=initial_data)

    today = timezone.now().date()
    for homework in homeworks:
        homework.is_overdue = homework.date_due < today
        homework.is_due_today = homework.date_due == today
        homework.total_students = homework.lesson.student_class.students.count()
        homework.assigned_count = DiaryEntry.objects.filter(
            homework=homework,
            student__student_class=homework.lesson.student_class
        ).values('student').distinct().count()

    homeworks_this_week = homeworks.filter(
        date_assigned__gte=today - timedelta(days=7)
    ).count()
    overdue_count = homeworks.filter(date_due__lt=today).count()

    context = {
        'teacher': teacher,
        'lessons': lessons,
        'homeworks': homeworks,
        'selected_lesson': selected_lesson,
        'form': form,
        'homeworks_this_week': homeworks_this_week,
        'overdue_count': overdue_count,
        'today': today,
    }

    return render(request, 'core/teacher/homework.html', context)


@login_required
@parent_required
def parent_children(request):
    parent = request.user
    children = Student.objects.filter(parent=parent).select_related('student_class', 'user')

    context = {
        'parent': parent,
        'children': children,
    }

    return render(request, 'core/parent/children.html', context)


@login_required
@student_required
def student_homeworks(request):
    student = get_object_or_404(Student, user=request.user)
    today = timezone.now().date()

    diary_entries = DiaryEntry.objects.filter(
        student=student,
        homework__isnull=False
    ).select_related('homework', 'lesson__subject', 'homework__teacher__user').order_by('homework__date_due')

    homeworks = {
        'overdue': [],
        'due_today': [],
        'future': [],
        'completed': []
    }

    for entry in diary_entries:
        homework = entry.homework
        if homework.date_due < today:
            homeworks['overdue'].append({
                'entry': entry,
                'homework': homework,
                'days_late': (today - homework.date_due).days
            })
        elif homework.date_due == today:
            homeworks['due_today'].append({
                'entry': entry,
                'homework': homework
            })
        else:
            homeworks['future'].append({
                'entry': entry,
                'homework': homework,
                'days_until': (homework.date_due - today).days
            })

    context = {
        'student': student,
        'homeworks': homeworks,
        'total_overdue': len(homeworks['overdue']),
        'total_due_today': len(homeworks['due_today']),
        'total_future': len(homeworks['future']),
        'today': today,
    }

    return render(request, 'core/student/homeworks.html', context)

@login_required
@parent_required
def parent_child_detail(request, student_id):
    parent = request.user
    child = get_object_or_404(Student, id=student_id, parent=parent)

    grades = Grade.objects.filter(student=child).select_related('subject', 'teacher__user').order_by('-date')

    grade_stats = {
        5: grades.filter(grade=5).count(),
        4: grades.filter(grade=4).count(),
        3: grades.filter(grade=3).count(),
        2: grades.filter(grade=2).count(),
    }

    avg_grade = grades.aggregate(Avg('grade'))['grade__avg']

    subject_stats = []
    subjects_with_grades = Subject.objects.filter(
        grade__student=child
    ).distinct()

    for subject in subjects_with_grades:
        subject_grades = grades.filter(subject=subject)
        subject_avg = subject_grades.aggregate(Avg('grade'))['grade__avg']

        if subject_avg:
            percentage = (subject_avg / 5.0) * 100
        else:
            percentage = 0

        subject_stats.append({
            'name': subject.name,
            'avg_grade': round(subject_avg, 2) if subject_avg else None,
            'percentage': round(percentage, 1),
        })

    today = timezone.now().date()
    monday = today - timedelta(days=today.weekday())
    friday = monday + timedelta(days=4)

    homework_current = Homework.objects.filter(
        lesson__student_class=child.student_class,
        date_due__range=[monday, friday]
    ).select_related('lesson__subject', 'teacher__user').order_by('date_due')

    for hw in homework_current:
        hw.is_overdue = hw.date_due < today
        hw.is_due_today = hw.date_due == today

    teachers = Teacher.objects.filter(
        lesson__student_class=child.student_class
    ).distinct().select_related('user')

    attendance_records = []
    attendance_percentage = 95
    present_days = 18
    absent_days = 1
    late_days = 0

    current_year = today.year
    if today.month < 9:
        current_year -= 1

    context = {
        'parent': parent,
        'child': child,
        'grades': grades,
        'grade_stats': grade_stats,
        'avg_grade': round(avg_grade, 2) if avg_grade else None,
        'grades_5': grade_stats[5],
        'grades_4': grade_stats[4],
        'grades_3': grade_stats[3],
        'grades_2': grade_stats[2],
        'subject_stats': subject_stats,
        'subjects': Subject.objects.all(),
        'homework_current': homework_current,
        'attendance_records': attendance_records,
        'attendance_percentage': attendance_percentage,
        'present_days': present_days,
        'absent_days': absent_days,
        'late_days': late_days,
        'teachers': teachers,
        'current_year': current_year,
    }

    return render(request, 'core/parent/child_detail.html', context)