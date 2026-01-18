import os
import django
import sys
from datetime import datetime, timedelta

# Настройка Django
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'bilibiliglibaldaotsnegapobrili.settings')
django.setup()

from core.models import *
from django.utils import timezone


def create_test_data():
    print("Создание тестовых данных...")

    # 1. Создаем специализацию
    spec, _ = Specialization.objects.get_or_create(
        name='Математический',
        description='Углубленное изучение математики'
    )

    # 2. Создаем предметы
    subjects_data = [
        ('Математика', 'Решение задач и примеров'),
        ('Русский язык', 'Грамматика и правописание'),
        ('Чтение', 'Литературное чтение'),
        ('Окружающий мир', 'Познание мира'),
        ('Физкультура', 'Физическая культура'),
        ('Рисование', 'Изобразительное искусство'),
        ('Музыка', 'Музыкальное искусство'),
    ]

    subjects = {}
    for name, description in subjects_data:
        subject, _ = Subject.objects.get_or_create(
            name=name,
            defaults={'description': description}
        )
        subjects[name] = subject
        print(f"Создан предмет: {name}")

    # 3. Создаем класс
    class_1a, _ = Class.objects.get_or_create(
        grade=1,
        letter='А',
        defaults={'specialization': spec}
    )

    # 4. Создаем учителя
    teacher_user, _ = User.objects.get_or_create(
        username='maria_teacher',
        defaults={
            'first_name': 'Мария',
            'last_name': 'Иванова',
            'email': 'maria@school.ru',
            'role': 'teacher'
        }
    )
    teacher_user.set_password('teacher123')
    teacher_user.save()

    teacher, _ = Teacher.objects.get_or_create(user=teacher_user)
    teacher.subjects.add(subjects['Математика'], subjects['Русский язык'])
    teacher.classes.add(class_1a)
    class_1a.class_teacher = teacher_user
    class_1a.save()

    # 5. Создаем еще одного учителя
    teacher2_user, _ = User.objects.get_or_create(
        username='anna_teacher',
        defaults={
            'first_name': 'Анна',
            'last_name': 'Петрова',
            'email': 'anna@school.ru',
            'role': 'teacher'
        }
    )
    teacher2_user.set_password('teacher123')
    teacher2_user.save()

    teacher2, _ = Teacher.objects.get_or_create(user=teacher2_user)
    teacher2.subjects.add(subjects['Чтение'], subjects['Окружающий мир'])
    teacher2.classes.add(class_1a)

    # 6. Создаем родителя
    parent_user, _ = User.objects.get_or_create(
        username='olga_parent',
        defaults={
            'first_name': 'Ольга',
            'last_name': 'Сидорова',
            'email': 'olga@mail.ru',
            'role': 'parent'
        }
    )
    parent_user.set_password('parent123')
    parent_user.save()

    # 7. Создаем ученика
    student_user, _ = User.objects.get_or_create(
        username='alex_student',
        defaults={
            'first_name': 'Алексей',
            'last_name': 'Сидоров',
            'email': 'alex@school.ru',
            'role': 'student'
        }
    )
    student_user.set_password('student123')
    student_user.save()

    student, _ = Student.objects.get_or_create(
        user=student_user,
        defaults={
            'student_class': class_1a,
            'parent': parent_user
        }
    )

    # 8. Создаем расписание уроков
    lessons_data = [
        # Понедельник
        ('mon', 1, 'Математика', teacher, '101'),
        ('mon', 2, 'Русский язык', teacher, '102'),
        ('mon', 3, 'Чтение', teacher2, '103'),
        ('mon', 4, 'Физкультура', None, 'спортзал'),

        # Вторник
        ('tue', 1, 'Окружающий мир', teacher2, '104'),
        ('tue', 2, 'Математика', teacher, '101'),
        ('tue', 3, 'Рисование', None, '105'),
        ('tue', 4, 'Музыка', None, '106'),

        # Среда
        ('wed', 1, 'Русский язык', teacher, '102'),
        ('wed', 2, 'Чтение', teacher2, '103'),
        ('wed', 3, 'Математика', teacher, '101'),
        ('wed', 4, 'Физкультура', None, 'спортзал'),

        # Четверг
        ('thu', 1, 'Окружающий мир', teacher2, '104'),
        ('thu', 2, 'Музыка', None, '106'),
        ('thu', 3, 'Рисование', None, '105'),
        ('thu', 4, 'Чтение', teacher2, '103'),

        # Пятница
        ('fri', 1, 'Математика', teacher, '101'),
        ('fri', 2, 'Русский язык', teacher, '102'),
        ('fri', 3, 'Физкультура', None, 'спортзал'),
        ('fri', 4, 'Окружающий мир', teacher2, '104'),
    ]

    for day, time_slot, subject_name, teacher_obj, room in lessons_data:
        subject = subjects[subject_name]
        Lesson.objects.get_or_create(
            student_class=class_1a,
            day=day,
            time_slot=time_slot,
            defaults={
                'subject': subject,
                'teacher': teacher_obj,
                'room': room
            }
        )

    print(f"Создано расписание для класса {class_1a}")

    # 9. Создаем домашние задания (на текущую неделю)
    today = timezone.now().date()
    start_of_week = today - timedelta(days=today.weekday())

    homework_data = [
        (start_of_week, start_of_week + timedelta(days=1), 'Математика', 'Решить задачи на странице 45-46'),
        (start_of_week, start_of_week + timedelta(days=2), 'Русский язык', 'Упражнение 123, выучить правило'),
        (start_of_week + timedelta(days=1), start_of_week + timedelta(days=3), 'Чтение',
         'Прочитать рассказ на стр. 56-60'),
        (start_of_week + timedelta(days=2), start_of_week + timedelta(days=4), 'Окружающий мир',
         'Подготовить доклад о животных'),
    ]

    for date_assigned, date_due, subject_name, description in homework_data:
        subject = subjects[subject_name]
        # Находим урок для этого предмета в нужный день
        lesson = Lesson.objects.filter(
            student_class=class_1a,
            subject=subject,
            day=date_assigned.strftime('%a').lower()[:3]
        ).first()

        if lesson:
            homework, _ = Homework.objects.get_or_create(
                lesson=lesson,
                date_assigned=date_assigned,
                defaults={
                    'date_due': date_due,
                    'description': description,
                    'teacher': teacher if subject_name in ['Математика', 'Русский язык'] else teacher2
                }
            )

    print("Созданы домашние задания")

    # 10. Создаем оценки
    grades_data = [
        (student, subjects['Математика'], 5, today - timedelta(days=7), teacher, 'Отлично!'),
        (student, subjects['Математика'], 4, today - timedelta(days=5), teacher, 'Хорошо'),
        (student, subjects['Русский язык'], 5, today - timedelta(days=6), teacher, 'Молодец'),
        (student, subjects['Русский язык'], 3, today - timedelta(days=4), teacher, 'Нужно повторить правило'),
        (student, subjects['Чтение'], 4, today - timedelta(days=3), teacher2, 'Хорошо читал'),
        (student, subjects['Окружающий мир'], 5, today - timedelta(days=2), teacher2, 'Отличный доклад'),
        (student, subjects['Физкультура'], 5, today - timedelta(days=1), None, 'Активно участвовал'),
        (student, subjects['Рисование'], 4, today, None, 'Красиво нарисовал'),
    ]

    for student_obj, subject_obj, grade_value, date, teacher_obj, comment in grades_data:
        # Находим соответствующий урок
        lesson = Lesson.objects.filter(
            student_class=student_obj.student_class,
            subject=subject_obj,
            day=date.strftime('%a').lower()[:3]
        ).first()

        grade, _ = Grade.objects.get_or_create(
            student=student_obj,
            subject=subject_obj,
            date=date,
            defaults={
                'grade': grade_value,
                'teacher': teacher_obj,
                'lesson': lesson,
                'comment': comment
            }
        )

    print("Созданы оценки")

    # 11. Создаем записи в дневнике (на текущую неделю)
    for i in range(5):  # Понедельник - Пятница
        date = start_of_week + timedelta(days=i)
        day_code = date.strftime('%a').lower()[:3]

        # Получаем уроки на этот день
        lessons = Lesson.objects.filter(
            student_class=class_1a,
            day=day_code
        ).order_by('time_slot')

        for lesson in lessons:
            # Находим домашнее задание для этого урока
            homework = Homework.objects.filter(
                lesson=lesson,
                date_assigned=date
            ).first()

            # Находим оценку для этого урока
            grade = Grade.objects.filter(
                student=student,
                lesson=lesson,
                date=date
            ).first()

            if homework or grade:
                DiaryEntry.objects.get_or_create(
                    student=student,
                    date=date,
                    lesson=lesson,
                    defaults={
                        'homework': homework,
                        'grade': grade
                    }
                )

    print("Созданы записи в дневнике")

    # 12. Создаем еще одного ученика для демонстрации
    student2_user, _ = User.objects.get_or_create(
        username='masha_student',
        defaults={
            'first_name': 'Маша',
            'last_name': 'Петрова',
            'email': 'masha@school.ru',
            'role': 'student'
        }
    )
    student2_user.set_password('student123')
    student2_user.save()

    student2, _ = Student.objects.get_or_create(
        user=student2_user,
        defaults={
            'student_class': class_1a,
            'parent': parent_user  # Один родитель на двух детей
        }
    )

    print("\n" + "=" * 50)
    print("✅ ТЕСТОВЫЕ ДАННЫЕ СОЗДАНЫ!")
    print("=" * 50)
    print("\nДанные для входа:")
    print("-" * 30)
    print("👨‍🎓 УЧЕНИК:")
    print("  Логин: alex_student")
    print("  Пароль: student123")
    print("\n👨‍🏫 УЧИТЕЛЬ:")
    print("  Логин: maria_teacher")
    print("  Пароль: teacher123")
    print("\n👨‍👦 РОДИТЕЛЬ:")
    print("  Логин: olga_parent")
    print("  Пароль: parent123")
    print("\n👑 АДМИНИСТРАТОР:")
    print("  Логин: admin")
    print("  Пароль: password123")
    print("\nСсылки:")
    print(f"  Главная: http://127.0.0.1:8000/")
    print(f"  Дневник: http://127.0.0.1:8000/student/diary/")
    print(f"  Оценки: http://127.0.0.1:8000/student/grades/")
    print(f"  Расписание: http://127.0.0.1:8000/schedule/")


if __name__ == '__main__':
    create_test_data()