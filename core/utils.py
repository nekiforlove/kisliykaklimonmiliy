from datetime import datetime, timedelta
from django.utils import timezone
from django.db.models import Q
from .models import *


def get_student_diary_data(student, week_dates=None, days=None):
    if not week_dates:
        today = timezone.now().date()
        monday = today - timedelta(days=today.weekday())
        week_dates = [monday + timedelta(days=i) for i in range(5)]

    if not days:
        days = ['Понедельник', 'Вторник', 'Среда', 'Четверг', 'Пятница']

    week_schedule = {}

    for i, day_date in enumerate(week_dates):
        day_code = get_day_code_from_name(days[i])

        lessons = Lesson.objects.filter(
            student_class=student.student_class,
            day=day_code
        ).select_related('subject', 'teacher__user').order_by('time_slot')

        diary_entries = []

        for lesson in lessons:
            diary_entry = DiaryEntry.objects.filter(
                student=student,
                date=day_date,
                lesson=lesson
            ).select_related('homework', 'grade').first()

            entry_data = {
                'lesson': lesson,
                'homework': diary_entry.homework if diary_entry else None,
                'grade': diary_entry.grade if diary_entry else None
            }

            diary_entries.append(entry_data)

        week_schedule[days[i]] = {
            'date': day_date,
            'entries': diary_entries
        }

    return week_schedule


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


def get_student_homework(student, date_range=None):
    if not date_range:
        today = timezone.now().date()
        start_date = today - timedelta(days=today.weekday())
        end_date = start_date + timedelta(days=4)
        date_range = [start_date, end_date]

    start_date, end_date = date_range

    diary_homeworks = DiaryEntry.objects.filter(
        student=student,
        date__range=(start_date, end_date),
        homework__isnull=False
    ).select_related('homework', 'lesson__subject', 'homework__teacher__user').order_by('date')

    class_homeworks = Homework.objects.filter(
        lesson__student_class=student.student_class,
        date_due__range=(start_date, end_date)
    ).select_related('lesson__subject', 'teacher__user').order_by('date_due')

    formatted_homeworks = []

    for entry in diary_homeworks:
        formatted_homeworks.append({
            'type': 'diary',
            'date_assigned': entry.date,
            'date_due': entry.homework.date_due,
            'subject': entry.lesson.subject.name,
            'description': entry.homework.description,
            'teacher': entry.homework.teacher.user.get_full_name() if entry.homework.teacher else '',
            'lesson': entry.lesson,
            'is_completed': check_homework_completion(student, entry.homework)
        })

    for homework in class_homeworks:
        if not DiaryEntry.objects.filter(student=student, homework=homework).exists():
            formatted_homeworks.append({
                'type': 'class',
                'date_assigned': homework.date_assigned,
                'date_due': homework.date_due,
                'subject': homework.lesson.subject.name,
                'description': homework.description,
                'teacher': homework.teacher.user.get_full_name() if homework.teacher else '',
                'lesson': homework.lesson,
                'is_completed': False
            })

    return {
        'homeworks': formatted_homeworks,
        'total_count': len(formatted_homeworks),
        'completed_count': sum(1 for hw in formatted_homeworks if hw['is_completed'])
    }


def check_homework_completion(student, homework):
    return False


def get_student_grades_summary(student, start_date=None, end_date=None):
    if not start_date:
        start_date = timezone.now().date() - timedelta(days=30)
    if not end_date:
        end_date = timezone.now().date()

    grades = Grade.objects.filter(
        student=student,
        date__range=(start_date, end_date)
    ).select_related('subject', 'teacher__user').order_by('-date')

    grade_stats = {
        5: grades.filter(grade=5).count(),
        4: grades.filter(grade=4).count(),
        3: grades.filter(grade=3).count(),
        2: grades.filter(grade=2).count(),
    }

    avg_grade = grades.aggregate(avg=models.Avg('grade'))['avg'] or 0

    grades_by_subject = {}
    for grade in grades:
        subject_name = grade.subject.name
        if subject_name not in grades_by_subject:
            grades_by_subject[subject_name] = []
        grades_by_subject[subject_name].append({
            'grade': grade.grade,
            'date': grade.date,
            'comment': grade.comment,
            'teacher': grade.teacher.user.get_full_name() if grade.teacher else ''
        })

    return {
        'recent_grades': list(grades[:10]),
        'grade_stats': grade_stats,
        'avg_grade': round(avg_grade, 2),
        'grades_by_subject': grades_by_subject,
        'total_count': grades.count()
    }


def create_diary_entry(student, date, lesson, homework=None, grade=None):
    entry, created = DiaryEntry.objects.get_or_create(
        student=student,
        date=date,
        lesson=lesson,
        defaults={'homework': homework, 'grade': grade}
    )

    if not created and (homework or grade):
        if homework:
            entry.homework = homework
        if grade:
            entry.grade = grade
        entry.save()

    return entry


def sync_homework_to_diary(homework):
    students = Student.objects.filter(student_class=homework.lesson.student_class)
    created_count = 0

    for student in students:
        entry, created = DiaryEntry.objects.get_or_create(
            student=student,
            date=homework.date_assigned,
            lesson=homework.lesson,
            defaults={'homework': homework}
        )

        if not created and entry.homework != homework:
            entry.homework = homework
            entry.save()
            created_count += 1
        elif created:
            created_count += 1

    return created_count


def sync_grade_to_diary(grade):
    if grade.lesson:
        DiaryEntry.objects.get_or_create(
            student=grade.student,
            date=grade.date,
            lesson=grade.lesson,
            defaults={'grade': grade}
        )
    return True