from django.urls import path

from tahfiz import views

app_name = 'tahfiz'

urlpatterns = [
    path('', views.halaqah, name='halaqah'),
    path('my-progress/', views.my_progress, name='my_progress'),
    path('student/<int:student_id>/', views.student_progress, name='student'),
    path('student/<int:student_id>/juz/', views.mark_juz, name='mark_juz'),
    path('student/<int:student_id>/juz/<int:pk>/remove/', views.remove_juz, name='remove_juz'),
    path('record/<int:pk>/delete/', views.delete_record, name='delete_record'),
]
