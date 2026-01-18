from django.core.management.base import BaseCommand
from django.utils import timezone
from core.models import Homework, Student, DiaryEntry


class Command(BaseCommand):
    help = 'Синхронизирует все домашние задания с дневниками учеников'

    def handle(self, *args, **options):
        all_homeworks = Homework.objects.all()
        total_synced = 0

        self.stdout.write(f'Начинаю синхронизацию {all_homeworks.count()} домашних заданий...')

        for homework in all_homeworks:
            # Получаем всех учеников класса
            students = Student.objects.filter(student_class=homework.lesson.student_class)

            for student in students:
                # Создаем или обновляем запись в дневнике
                entry, created = DiaryEntry.objects.get_or_create(
                    student=student,
                    date=homework.date_assigned,
                    lesson=homework.lesson,
                    defaults={'homework': homework}
                )

                # Если запись уже существует, обновляем домашнее задание
                if not created and entry.homework != homework:
                    entry.homework = homework
                    entry.save()
                    total_synced += 1
                elif created:
                    total_synced += 1

            self.stdout.write(
                self.style.SUCCESS(
                    f'✓ Синхронизировано ДЗ "{homework.description[:30]}..." для класса {homework.lesson.student_class}'
                )
            )

        self.stdout.write(
            self.style.SUCCESS(f'✅ Всего синхронизировано {total_synced} записей в дневниках')
        )