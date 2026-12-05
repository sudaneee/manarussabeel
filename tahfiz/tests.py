from datetime import date

from django.test import TestCase
from django.urls import reverse

from academics.models import SchoolClass, Section
from accounts.models import User
from staff.models import Teacher
from students.models import Guardian, Student
from tahfiz.models import HifzRecord, JuzCompletion, hifz_summary
from tahfiz.quran import JUZ_STARTS, SURAHS, juz_of


class QuranDataTests(TestCase):
    def test_reference_data_totals(self):
        self.assertEqual(len(SURAHS), 114)
        self.assertEqual(sum(s[3] for s in SURAHS), 6236)
        self.assertEqual(len(JUZ_STARTS), 30)

    def test_juz_boundaries(self):
        self.assertEqual(juz_of(1, 1), 1)
        self.assertEqual(juz_of(2, 141), 1)
        self.assertEqual(juz_of(2, 142), 2)
        self.assertEqual(juz_of(18, 75), 16)
        self.assertEqual(juz_of(67, 1), 29)
        self.assertEqual(juz_of(114, 6), 30)


class HifzTrackerTests(TestCase):
    def setUp(self):
        cts = SchoolClass.objects.create(name='CTS Year 1', level='CTS', order=1)
        self.section_a = Section.objects.create(school_class=cts, name='A')
        self.section_b = Section.objects.create(school_class=cts, name='B')

        self.parent_user = User.objects.create_user('parent', 'p@manar.test', 'x', role='parent')
        guardian = Guardian.objects.create(user=self.parent_user, name='Parent', phone='0800')
        self.student_user = User.objects.create_user('stu', 's@manar.test', 'x', role='student')
        self.student = Student.objects.create(
            first_name='Aisha', last_name='Musa', gender='Female', school_class=cts,
            section=self.section_a, guardian=guardian, user=self.student_user,
        )
        self.other = Student.objects.create(
            first_name='Umar', last_name='Bello', gender='Male', school_class=cts, section=self.section_b,
        )

        self.teacher_user = User.objects.create_user('t', 't@manar.test', 'x', role='teacher')
        teacher = Teacher.objects.create(user=self.teacher_user, first_name='T', last_name='U', gender='Male')
        teacher.sections.set([self.section_a])

    def _record_payload(self, **overrides):
        data = {
            'section_id': self.section_a.pk, 'student_id': self.student.pk, 'date': '2026-12-01',
            'kind': 'sabaq', 'surah': 78, 'from_ayah': 1, 'to_ayah': 5, 'rating': 'good', 'mistakes': 1, 'notes': '',
        }
        data.update(overrides)
        return data

    def test_teacher_records_a_recitation_for_their_halaqah(self):
        self.client.force_login(self.teacher_user)
        resp = self.client.post(reverse('tahfiz:halaqah'), self._record_payload())
        self.assertEqual(resp.status_code, 302)
        record = HifzRecord.objects.get()
        self.assertEqual((record.surah, record.from_ayah, record.to_ayah, record.juz), (78, 1, 5, 30))
        self.assertEqual(record.recorded_by, self.teacher_user)
        self.assertEqual(record.passage, "An-Naba' 1–5")

    def test_ayah_range_is_validated_against_the_surah(self):
        self.client.force_login(self.teacher_user)
        # An-Naba' has 40 ayat.
        self.client.post(reverse('tahfiz:halaqah'), self._record_payload(to_ayah=41))
        self.client.post(reverse('tahfiz:halaqah'), self._record_payload(from_ayah=6, to_ayah=5))
        self.assertFalse(HifzRecord.objects.exists())

    def test_teacher_cannot_record_for_another_halaqah(self):
        self.client.force_login(self.teacher_user)
        # A halaqah outside the teacher's own is ignored; nothing is saved.
        self.client.post(reverse('tahfiz:halaqah'), self._record_payload(
            section_id=self.section_b.pk, student_id=self.other.pk))
        self.assertFalse(HifzRecord.objects.exists())
        # Nor can a student from another halaqah be slipped into their own.
        resp = self.client.post(reverse('tahfiz:halaqah'), self._record_payload(student_id=self.other.pk))
        self.assertEqual(resp.status_code, 404)
        self.assertFalse(HifzRecord.objects.exists())
        resp = self.client.post(reverse('tahfiz:student', args=[self.other.pk]), self._record_payload())
        self.assertFalse(HifzRecord.objects.exists())

    def test_parent_and_student_see_progress_but_cannot_record(self):
        for user in (self.parent_user, self.student_user):
            self.client.force_login(user)
            resp = self.client.get(reverse('tahfiz:student', args=[self.student.pk]))
            self.assertEqual(resp.status_code, 200)
            self.assertNotContains(resp, 'Record a Recitation')
            self.client.post(reverse('tahfiz:student', args=[self.student.pk]), self._record_payload())
            self.assertFalse(HifzRecord.objects.exists())
            # ...and cannot see someone else's child.
            resp = self.client.get(reverse('tahfiz:student', args=[self.other.pk]))
            self.assertRedirects(resp, reverse('portal:home'), fetch_redirect_response=False)

    def test_parent_with_one_child_goes_straight_to_their_page(self):
        self.client.force_login(self.parent_user)
        resp = self.client.get(reverse('tahfiz:my_progress'))
        self.assertRedirects(resp, reverse('tahfiz:student', args=[self.student.pk]), fetch_redirect_response=False)

    def test_marking_juz_complete_updates_summary_and_is_unique(self):
        self.client.force_login(self.teacher_user)
        url = reverse('tahfiz:mark_juz', args=[self.student.pk])
        self.client.post(url, {'juz': 30, 'date_completed': '2026-11-01', 'score': 90})
        self.client.post(url, {'juz': 30, 'date_completed': '2026-11-02', 'score': 95})
        self.client.post(url, {'juz': 29, 'date_completed': '2026-11-20'})
        self.assertEqual(JuzCompletion.objects.filter(student=self.student).count(), 2)
        summary = hifz_summary(self.student)
        self.assertEqual(summary['completed_count'], 2)
        self.assertEqual(summary['percent'], 7)
        self.assertEqual({c['n'] for c in summary['juz_grid'] if c['done']}, {29, 30})

    def test_teacher_can_delete_a_record_in_their_halaqah(self):
        record = HifzRecord.objects.create(student=self.student, date=date(2026, 12, 1), surah=1, from_ayah=1, to_ayah=7)
        self.client.force_login(self.teacher_user)
        self.client.post(reverse('tahfiz:delete_record', args=[record.pk]))
        self.assertFalse(HifzRecord.objects.exists())

    def test_halaqah_form_continues_from_the_last_lesson(self):
        HifzRecord.objects.create(student=self.student, date=date(2026, 12, 1), surah=78, from_ayah=1, to_ayah=10)
        self.client.force_login(self.teacher_user)
        resp = self.client.get(reverse('tahfiz:halaqah'), {'section_id': self.section_a.pk})
        form = resp.context['rows'][0]['form']
        self.assertEqual(form.initial['surah'], 78)
        self.assertEqual(form.initial['from_ayah'], 11)
