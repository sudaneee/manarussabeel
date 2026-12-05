from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone

from tahfiz.quran import JUZ_CHOICES, SURAH_CHOICES, ayah_count, juz_of, surah_arabic, surah_name


class HifzRecord(models.Model):
    """
    One recitation a student made to their teacher on a given day: a new
    lesson (sabaq), recent revision (sabqi) or older revision (manzil),
    covering surah:from_ayah to surah:to_ayah, with the teacher's rating.
    """

    class Kind(models.TextChoices):
        SABAQ = 'sabaq', 'New Lesson (Sabaq)'
        SABQI = 'sabqi', 'Recent Revision (Sabqi)'
        MANZIL = 'manzil', 'Revision (Manzil)'

    class Rating(models.TextChoices):
        EXCELLENT = 'excellent', 'Excellent (Mumtaz)'
        GOOD = 'good', 'Good (Jayyid)'
        FAIR = 'fair', 'Fair (Maqbul)'
        REPEAT = 'repeat', 'Repeat (I\'adah)'

    student = models.ForeignKey('students.Student', on_delete=models.CASCADE, related_name='hifz_records')
    date = models.DateField(default=timezone.localdate)
    kind = models.CharField(max_length=10, choices=Kind.choices, default=Kind.SABAQ)
    surah = models.PositiveSmallIntegerField(choices=SURAH_CHOICES)
    from_ayah = models.PositiveSmallIntegerField()
    to_ayah = models.PositiveSmallIntegerField()
    rating = models.CharField(max_length=10, choices=Rating.choices, default=Rating.GOOD)
    mistakes = models.PositiveSmallIntegerField(default=0, help_text='Number of mistakes made while reciting.')
    notes = models.CharField(max_length=255, blank=True)

    term = models.ForeignKey('academics.Term', on_delete=models.SET_NULL, null=True, blank=True, related_name='hifz_records')
    recorded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='hifz_records_made',
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date', '-created_at']
        indexes = [models.Index(fields=['student', '-date'])]

    def __str__(self):
        return f'{self.student} — {self.get_kind_display()} — {self.passage}'

    def clean(self):
        count = ayah_count(self.surah)
        if not count:
            raise ValidationError({'surah': 'Choose a surah.'})
        if not self.from_ayah or not self.to_ayah:
            return
        if self.from_ayah < 1 or self.from_ayah > count:
            raise ValidationError({'from_ayah': f'{surah_name(self.surah)} has {count} ayat.'})
        if self.to_ayah < self.from_ayah or self.to_ayah > count:
            raise ValidationError({'to_ayah': f'Must be between {self.from_ayah} and {count}.'})

    @property
    def surah_name(self):
        return surah_name(self.surah)

    @property
    def surah_arabic(self):
        return surah_arabic(self.surah)

    @property
    def passage(self):
        if self.from_ayah == self.to_ayah:
            return f'{self.surah_name} {self.from_ayah}'
        return f'{self.surah_name} {self.from_ayah}–{self.to_ayah}'

    @property
    def ayat(self):
        return self.to_ayah - self.from_ayah + 1

    @property
    def juz(self):
        return juz_of(self.surah, self.from_ayah)

    @property
    def rating_badge(self):
        return {'excellent': 'badge-success', 'good': 'badge-info', 'fair': 'badge-warning', 'repeat': 'badge-danger'}[self.rating]


class JuzCompletion(models.Model):
    """
    A juz' the student has finished memorizing and been tested on. A
    student's overall progress is the number of these, out of 30. Kept
    separate from the daily records because students do not memorize in
    order (many start from Juz' 'Amma), and because "completed" means
    passed a test, not just recited once.
    """

    student = models.ForeignKey('students.Student', on_delete=models.CASCADE, related_name='juz_completions')
    juz = models.PositiveSmallIntegerField(choices=JUZ_CHOICES)
    date_completed = models.DateField(default=timezone.localdate)
    score = models.PositiveSmallIntegerField(null=True, blank=True, help_text='Test score out of 100, if tested.')
    notes = models.CharField(max_length=255, blank=True)
    recorded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='juz_completions_made',
    )

    class Meta:
        ordering = ['juz']
        unique_together = ('student', 'juz')

    def __str__(self):
        return f"{self.student} — Juz' {self.juz}"


def hifz_summary(student):
    """Everything the progress views show about one student, in one place."""
    completed = set(student.juz_completions.values_list('juz', flat=True))
    last_sabaq = student.hifz_records.filter(kind=HifzRecord.Kind.SABAQ).first()
    return {
        'completed_juz': completed,
        'completed_count': len(completed),
        'percent': round(len(completed) / 30 * 100),
        'juz_grid': [{'n': n, 'done': n in completed} for n in range(1, 31)],
        'last_sabaq': last_sabaq,
        'last_record': student.hifz_records.first(),
    }
