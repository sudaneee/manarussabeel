"""
Seeds the core academic structure: the current session/term, one fee band
per Tahfeez section, the classes in each section with their halaqah groups
(Sections A/B), and the subjects taught in each section.

Class names here must match admissions.models.CLASS_LEVEL_MAP, which is
how an admitted application is matched to a class on enrolment.

Usage: python manage.py seed_academics
"""

from django.core.management.base import BaseCommand

from academics.models import AcademicSession, FeeBand, SchoolClass, Section, Subject, Term
from website.models import SchoolSettings

# (class name, section code, halaqah groups, fee band)
CLASS_LIST = [
    ('CTS Year 1', 'CTS', ['A', 'B'], 'Children Tahfeez'),
    ('CTS Year 2', 'CTS', ['A', 'B'], 'Children Tahfeez'),
    ('CTS Year 3', 'CTS', ['A', 'B'], 'Children Tahfeez'),
    ('CTS Year 4', 'CTS', ['A', 'B'], 'Children Tahfeez'),
    ('FTT Year 1', 'FTT', ['A'], 'Fast Track Tahfeez'),
    ('FTT Year 2', 'FTT', ['A'], 'Fast Track Tahfeez'),
    ('Evening Tahfeez', 'ES', ['A', 'B'], 'Evening Tahfeez'),
    ('Weekend Tahfeez', 'WKS', ['A'], 'Weekend Tahfeez'),
    ('Women Tahfeez', 'WTS', ['A'], 'Women Tahfeez'),
]

FEE_BANDS = ['Children Tahfeez', 'Fast Track Tahfeez', 'Evening Tahfeez', 'Weekend Tahfeez', 'Women Tahfeez']

_CORE = ["Hifz (Qur'an Memorization)", "Muraja'ah (Revision)", 'Tajweed']
SUBJECTS_BY_LEVEL = {
    'CTS': _CORE + ['Arabic Language', 'Islamic Studies', 'Adab & Akhlaq', 'Arabic Writing (Khatt)'],
    'FTT': _CORE + ['Arabic Language', 'Islamic Studies'],
    'ES': _CORE + ['Islamic Studies'],
    'WKS': _CORE + ['Islamic Studies'],
    'WTS': _CORE + ['Islamic Studies', 'Fiqh of Women'],
}


class Command(BaseCommand):
    help = 'Seed academic sessions/terms, fee bands, classes, sections and subjects.'

    def handle(self, *args, **options):
        school = SchoolSettings.get_solo()

        session, _ = AcademicSession.objects.get_or_create(name=school.current_session, defaults={'is_current': True})
        if not AcademicSession.objects.filter(is_current=True).exists():
            session.is_current = True
            session.save()
        term, _ = Term.objects.get_or_create(session=session, name='first', defaults={'is_current': True})
        if not Term.objects.filter(is_current=True).exists():
            term.is_current = True
            term.save()
        self.stdout.write(self.style.SUCCESS(f'Session: {session.name} — Current term: {term.get_name_display()}'))

        bands = {}
        for name in FEE_BANDS:
            band, _ = FeeBand.objects.get_or_create(name=name)
            bands[name] = band
        self.stdout.write(self.style.SUCCESS(f'Fee bands: {", ".join(bands)}'))

        for order, (name, level, sections, band_name) in enumerate(CLASS_LIST):
            school_class, _ = SchoolClass.objects.update_or_create(
                name=name, defaults={'level': level, 'fee_band': bands[band_name], 'order': order},
            )
            for section_name in sections:
                Section.objects.get_or_create(school_class=school_class, name=section_name)
        self.stdout.write(self.style.SUCCESS(f'Classes: {len(CLASS_LIST)} with sections'))

        subject_count = 0
        for level, subjects in SUBJECTS_BY_LEVEL.items():
            for subject_name in subjects:
                Subject.objects.get_or_create(name=subject_name, level=level)
                subject_count += 1
        self.stdout.write(self.style.SUCCESS(f'Subjects: {subject_count} rows across {len(SUBJECTS_BY_LEVEL)} levels'))
