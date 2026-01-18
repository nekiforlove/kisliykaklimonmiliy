from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import *


class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'first_name', 'last_name', 'role', 'is_staff')
    list_filter = ('role', 'is_staff', 'is_superuser')
    search_fields = ('username', 'first_name', 'last_name', 'email')  # Добавьте search_fields
    fieldsets = UserAdmin.fieldsets + (
        ('Дополнительная информация', {'fields': ('role', 'phone', 'address', 'birth_date')}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Дополнительная информация', {'fields': ('role', 'phone', 'address', 'birth_date')}),
    )


class ClassAdmin(admin.ModelAdmin):
    list_display = ('grade', 'letter', 'specialization', 'class_teacher', 'students_count')
    list_filter = ('grade', 'specialization')
    search_fields = (
    'grade', 'letter', 'specialization__name', 'class_teacher__first_name', 'class_teacher__last_name')  # Добавьте это!

    def students_count(self, obj):
        return obj.students.count()

    students_count.short_description = 'Количество учеников'


class StudentAdmin(admin.ModelAdmin):
    list_display = ('user', 'student_class', 'parent', 'get_full_name')
    list_filter = ('student_class',)
    search_fields = (
    'user__first_name', 'user__last_name', 'user__username', 'student_class__grade', 'student_class__letter')
    raw_id_fields = ('user',)
    autocomplete_fields = ['student_class', 'parent']  # Это требует search_fields в ClassAdmin и UserAdmin

    def get_full_name(self, obj):
        return obj.user.get_full_name()

    get_full_name.short_description = 'Полное имя'


class TeacherAdmin(admin.ModelAdmin):
    list_display = ('user', 'get_subjects_display', 'get_classes_display')
    filter_horizontal = ('subjects', 'classes')
    raw_id_fields = ('user',)
    search_fields = ('user__first_name', 'user__last_name', 'user__username')  # Добавьте search_fields

    def get_subjects_display(self, obj):
        return ", ".join([s.name for s in obj.subjects.all()])

    get_subjects_display.short_description = 'Предметы'

    def get_classes_display(self, obj):
        return ", ".join([str(c) for c in obj.classes.all()])

    get_classes_display.short_description = 'Классы'


# Регистрация моделей
admin.site.register(User, CustomUserAdmin)
admin.site.register(Specialization)
admin.site.register(Subject)
admin.site.register(Class, ClassAdmin)
admin.site.register(Student, StudentAdmin)
admin.site.register(Teacher, TeacherAdmin)
admin.site.register(Lesson)
admin.site.register(Grade)
admin.site.register(Homework)
admin.site.register(DiaryEntry)