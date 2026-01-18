from django.urls import path
from . import views

urlpatterns = [
    # Аутентификация
    path('login/', views.custom_login, name='login'),
    path('logout/', views.custom_logout, name='logout'),

    # Общие
    path('', views.dashboard, name='dashboard'),
    path('schedule/', views.schedule_view, name='schedule_view'),  # Перенаправляющий маршрут

    # Студенты
    path('student/diary/', views.student_diary, name='student_diary'),
    path('student/grades/', views.student_grades, name='student_grades'),
    path('student/schedule/', views.student_schedule, name='student_schedule'),  # НОВЫЙ
    path('student/homeworks/', views.student_homeworks, name='student_homeworks'),

    # Учителя
    path('teacher/gradebook/', views.teacher_gradebook, name='teacher_gradebook'),
    path('teacher/grade/add/', views.edit_grade, name='add_grade'),
    path('teacher/grade/edit/<int:grade_id>/', views.edit_grade, name='edit_grade'),
    path('teacher/grade/delete/<int:grade_id>/', views.delete_grade, name='delete_grade'),
    path('teacher/homework/', views.homework_management, name='homework_management'),
    path('teacher/homework/edit/<int:homework_id>/', views.edit_homework, name='edit_homework'),
    path('teacher/homework/delete/<int:homework_id>/', views.delete_homework, name='delete_homework'),
    path('teacher/schedule/', views.teacher_schedule, name='teacher_schedule'),  # НОВЫЙ

    # Родители
    path('parent/children/', views.parent_children, name='parent_children'),
    path('parent/child/<int:student_id>/', views.parent_child_detail, name='parent_child_detail'),
    path('parent/schedule/', views.parent_schedule, name='parent_schedule'),
    path('parent/schedule/<int:student_id>/', views.parent_schedule, name='parent_schedule_child'),
]