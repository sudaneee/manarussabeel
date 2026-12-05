"""
Seeds a starting fee schedule (new + continuing students) for every Tahfeez
section, for the current academic session.

!!! PLACEHOLDER AMOUNTS !!!
The figures below are NOT the school's real fees: they were not provided
when this system was set up. Replace them with the real schedule here
(then re-run this command) or edit them in the Superadmin Console under
Fees & Payments -> Fee Structures, before any invoice is generated. Once an
invoice is generated from a structure it locks, by design.

Usage: python manage.py seed_fee_structures
"""

from django.core.management.base import BaseCommand, CommandError

from academics.models import AcademicSession, FeeBand
from finance.models import FeeStructure, FeeStructureItem

# (band, [(category, amount, is_optional), ...]) for new students, itemized. PLACEHOLDERS.
NEW_STUDENT_FEES = {
    'Children Tahfeez': [
        ('Registration', 5000, False), ('Tuition', 20000, False), ('Uniform', 8000, False),
        ('Mushaf & Books', 5000, False), ('Examination', 2000, False),
    ],
    'Fast Track Tahfeez': [
        ('Registration', 5000, False), ('Tuition', 30000, False), ('Uniform', 8000, False),
        ('Mushaf & Books', 5000, False), ('Examination', 2000, False),
    ],
    'Evening Tahfeez': [
        ('Registration', 3000, False), ('Tuition', 10000, False), ('Mushaf & Books', 5000, False),
    ],
    'Weekend Tahfeez': [
        ('Registration', 3000, False), ('Tuition', 8000, False), ('Mushaf & Books', 5000, False),
    ],
    'Women Tahfeez': [
        ('Registration', 3000, False), ('Tuition', 10000, False), ('Mushaf & Books', 5000, False),
    ],
}

# Flat termly amount for continuing students. PLACEHOLDERS.
CONTINUING_STUDENT_FEES = {
    'Children Tahfeez': 20000, 'Fast Track Tahfeez': 30000, 'Evening Tahfeez': 10000,
    'Weekend Tahfeez': 8000, 'Women Tahfeez': 10000,
}


class Command(BaseCommand):
    help = 'Seed a starting (placeholder) fee schedule, new + continuing, for the current academic session.'

    def handle(self, *args, **options):
        session = AcademicSession.get_current()
        if not session:
            raise CommandError('No current academic session — run `python manage.py seed_academics` first.')

        created_structures = 0
        for band_name, items in NEW_STUDENT_FEES.items():
            band = FeeBand.objects.filter(name=band_name).first()
            if not band:
                self.stderr.write(self.style.WARNING(f'Fee band "{band_name}" not found — skipping.'))
                continue
            structure, made = FeeStructure.objects.get_or_create(
                session=session, fee_band=band, student_category='new',
            )
            if structure.is_locked:
                self.stdout.write(self.style.WARNING(f'{structure} is locked (invoices already generated) — leaving as-is.'))
                continue
            structure.items.all().delete()
            FeeStructureItem.objects.bulk_create([
                FeeStructureItem(fee_structure=structure, category=cat, amount=amt, is_optional=opt)
                for cat, amt, opt in items
            ])
            created_structures += 1 if made else 0

        for band_name, flat_amount in CONTINUING_STUDENT_FEES.items():
            band = FeeBand.objects.filter(name=band_name).first()
            if not band:
                continue
            structure, made = FeeStructure.objects.get_or_create(
                session=session, fee_band=band, student_category='continuing',
            )
            if structure.is_locked:
                self.stdout.write(self.style.WARNING(f'{structure} is locked (invoices already generated) — leaving as-is.'))
                continue
            structure.items.all().delete()
            FeeStructureItem.objects.create(fee_structure=structure, category='Termly Fee', amount=flat_amount)
            created_structures += 1 if made else 0

        self.stdout.write(self.style.SUCCESS(
            f'Fee structures ready for {session.name}: '
            f'{FeeStructure.objects.filter(session=session).count()} total.'
        ))
