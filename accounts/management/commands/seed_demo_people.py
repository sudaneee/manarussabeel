"""
Links the four demo accounts to real domain records, so logging in as
teacher@manar.test / parent@manar.test / student@manar.test lands on
coherent, cross-referenced data: Ustadh Abdullahi Usman teaches CTS Year 2
and FTT Year 1; Ibrahim Musa is parent to Aisha Ibrahim (CTS Year 2) and
Muhammad Ibrahim (FTT Year 1).

Run seed_demo_users and seed_academics first.
Usage: python manage.py seed_demo_people
"""

from django.core.management.base import BaseCommand, CommandError

from academics.models import Section, Subject
from accounts.models import User
from staff.models import Teacher
from students.models import Guardian, Student


class Command(BaseCommand):
    help = 'Link demo accounts to real Teacher/Guardian/Student records.'

    def handle(self, *args, **options):
        try:
            teacher_user = User.objects.get(email='teacher@manar.test')
            parent_user = User.objects.get(email='parent@manar.test')
            student_user = User.objects.get(email='student@manar.test')
        except User.DoesNotExist:
            raise CommandError('Demo users not found — run `python manage.py seed_demo_users` first.')

        try:
            cts2a = Section.objects.get(school_class__name='CTS Year 2', name='A')
            ftt1a = Section.objects.get(school_class__name='FTT Year 1', name='A')
            cts2b = Section.objects.get(school_class__name='CTS Year 2', name='B')
        except Section.DoesNotExist:
            raise CommandError('Classes/sections not found — run `python manage.py seed_academics` first.')

        guardian, _ = Guardian.objects.update_or_create(
            user=parent_user,
            defaults=dict(name='Ibrahim Musa', relationship='Father', phone='08000000001',
                          email=parent_user.email, address='No. 12 Almara Street, Suleja, Niger State',
                          occupation='Civil Servant'),
        )

        Student.objects.update_or_create(
            first_name='Aisha', last_name='Ibrahim',
            defaults=dict(gender='Female', school_class=cts2a.school_class, section=cts2a, guardian=guardian),
        )
        Student.objects.update_or_create(
            first_name='Muhammad', last_name='Ibrahim', user=student_user,
            defaults=dict(gender='Male', school_class=ftt1a.school_class, section=ftt1a, guardian=guardian),
        )

        teacher, _ = Teacher.objects.update_or_create(
            user=teacher_user,
            defaults=dict(first_name='Abdullahi', last_name='Usman', gender='Male', department='Tahfeez',
                          qualification="Hafiz, Ijazah in Hafs 'an 'Asim", phone='08000000002', email=teacher_user.email),
        )
        hifz_subjects = Subject.objects.filter(name__in=["Hifz (Qur'an Memorization)", 'Tajweed'])
        teacher.subjects.set(hifz_subjects)
        teacher.sections.set([ftt1a, cts2b, cts2a])

        self.stdout.write(self.style.SUCCESS(
            'Linked: Abdullahi Usman (teacher), Ibrahim Musa (parent) with Aisha & Muhammad Ibrahim (student).'
        ))
