from django.contrib import admin

from tahfiz.models import HifzRecord, JuzCompletion


@admin.register(HifzRecord)
class HifzRecordAdmin(admin.ModelAdmin):
    list_display = ('date', 'student', 'kind', 'passage', 'rating', 'mistakes', 'recorded_by')
    list_filter = ('kind', 'rating', 'date', 'student__school_class')
    search_fields = ('student__first_name', 'student__last_name', 'student__admission_number')
    date_hierarchy = 'date'


@admin.register(JuzCompletion)
class JuzCompletionAdmin(admin.ModelAdmin):
    list_display = ('student', 'juz', 'date_completed', 'score', 'recorded_by')
    list_filter = ('juz',)
    search_fields = ('student__first_name', 'student__last_name', 'student__admission_number')
