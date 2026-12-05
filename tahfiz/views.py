from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from academics.models import Term
from academics.utils import sections_for_user
from accounts.decorators import role_required, staff_required
from students.models import Student
from tahfiz.forms import HifzRecordForm, JuzCompletionForm
from tahfiz.models import HifzRecord, JuzCompletion, hifz_summary
from tahfiz.quran import SURAHS


def can_view_student(user, student):
    """Same rule as report cards: admins see everyone, teachers only their
    own halaqat, parents their own children, students themselves."""
    if user.role == 'admin':
        return True
    if user.role == 'teacher':
        return can_edit_student(user, student)
    if user.role == 'parent':
        return bool(student.guardian and student.guardian.user_id == user.id)
    if user.role == 'student':
        return student.user_id == user.id
    return False


def can_edit_student(user, student):
    if user.role == 'admin':
        return True
    if user.role == 'teacher':
        return bool(student.section_id) and sections_for_user(user).filter(pk=student.section_id).exists()
    return False


def _save_record(request, student, form):
    record = form.save(commit=False)
    record.student = student
    record.recorded_by = request.user
    record.term = Term.get_current()
    record.save()
    messages.success(request, f'Recorded for {student.full_name}: {record.get_kind_display()}, {record.passage}.')
    return record


@staff_required
def halaqah(request):
    """The teacher's daily screen: pick a halaqah (class section), see each
    student's progress and today's recitations, and record new ones."""
    sections = sections_for_user(request.user)
    section_id = request.POST.get('section_id') or request.GET.get('section_id')
    section = sections.filter(pk=section_id).first() if section_id else sections.first()
    date_str = request.GET.get('date') or timezone.localdate().isoformat()

    error_form, error_student_id = None, None
    if request.method == 'POST' and section:
        student = get_object_or_404(Student, pk=request.POST.get('student_id'), section=section)
        form = HifzRecordForm(request.POST)
        if form.is_valid():
            _save_record(request, student, form)
            return redirect(f'{request.path}?section_id={section.pk}&date={form.cleaned_data["date"].isoformat()}')
        error_form, error_student_id = form, student.pk
        messages.error(request, f'Could not save the record for {student.full_name}. Check the highlighted fields.')

    rows = []
    if section:
        students = Student.objects.filter(section=section, status='Active').order_by('last_name', 'first_name')
        todays = {}
        for r in HifzRecord.objects.filter(student__in=students, date=date_str).order_by('created_at'):
            todays.setdefault(r.student_id, []).append(r)
        for student in students:
            summary = hifz_summary(student)
            last = summary['last_sabaq']
            # Pre-fill the form so the next new lesson continues where the last
            # one stopped. If that surah is finished, leave the surah blank:
            # students go forwards or backwards (e.g. Juz' 'Amma), so the
            # teacher picks the next one.
            initial = {'date': date_str, 'kind': HifzRecord.Kind.SABAQ}
            if last and last.to_ayah < _ayahs(last.surah):
                initial['surah'] = last.surah
                initial['from_ayah'] = last.to_ayah + 1
            form = error_form if error_student_id == student.pk else HifzRecordForm(initial=initial)
            rows.append({
                'student': student, 'summary': summary, 'today': todays.get(student.pk, []),
                'form': form, 'open': error_student_id == student.pk,
            })

    return render(request, 'tahfiz/halaqah.html', {
        'active_nav': 'hifz_halaqah', 'sections': sections, 'section': section, 'date': date_str, 'rows': rows,
    })


def _ayahs(surah):
    return SURAHS[surah - 1][3]


@role_required('admin', 'teacher', 'parent', 'student')
def student_progress(request, student_id):
    student = get_object_or_404(Student.objects.select_related('school_class', 'section', 'guardian'), pk=student_id)
    if not can_view_student(request.user, student):
        messages.error(request, "You do not have permission to view that student's progress.")
        return redirect('portal:home')

    can_edit = can_edit_student(request.user, student)
    record_form = HifzRecordForm(initial={'date': timezone.localdate(), 'kind': HifzRecord.Kind.SABAQ})
    if request.method == 'POST' and can_edit:
        record_form = HifzRecordForm(request.POST)
        if record_form.is_valid():
            _save_record(request, student, record_form)
            return redirect('tahfiz:student', student_id=student.pk)
        messages.error(request, 'Could not save the record. Check the highlighted fields.')

    records = student.hifz_records.select_related('recorded_by')
    kind = request.GET.get('kind', '')
    if kind in HifzRecord.Kind.values:
        records = records.filter(kind=kind)

    return render(request, 'tahfiz/student.html', {
        'active_nav': 'hifz_my' if request.user.role in ('parent', 'student') else 'hifz_halaqah',
        'student': student, 'summary': hifz_summary(student),
        'records': records[:60], 'kind': kind, 'kinds': HifzRecord.Kind.choices,
        'completions': student.juz_completions.select_related('recorded_by'),
        'can_edit': can_edit, 'record_form': record_form,
        'juz_form': JuzCompletionForm(student=student, initial={'date_completed': timezone.localdate()}) if can_edit else None,
    })


@role_required('parent', 'student')
def my_progress(request):
    """Students go straight to their own page; parents pick a child."""
    if request.user.role == 'student':
        student = getattr(request.user, 'student_profile', None)
        if student:
            return redirect('tahfiz:student', student_id=student.pk)
        children = []
    else:
        guardian = getattr(request.user, 'guardian_profile', None)
        children = list(guardian.children.all()) if guardian else []
        if len(children) == 1:
            return redirect('tahfiz:student', student_id=children[0].pk)
    return render(request, 'tahfiz/my_progress.html', {
        'active_nav': 'hifz_my',
        'children': [{'student': c, 'summary': hifz_summary(c)} for c in children],
    })


@staff_required
@require_POST
def mark_juz(request, student_id):
    student = get_object_or_404(Student, pk=student_id)
    if not can_edit_student(request.user, student):
        messages.error(request, 'You can only update students in your own halaqat.')
        return redirect('portal:home')
    form = JuzCompletionForm(request.POST, student=student)
    if form.is_valid():
        completion = form.save(commit=False)
        completion.student = student
        completion.recorded_by = request.user
        completion.save()
        total = student.juz_completions.count()
        messages.success(request, f"Juz' {completion.juz} marked complete for {student.full_name} ({total}/30).")
        if total == 30:
            messages.success(request, f'Allahu Akbar! {student.full_name} has completed the whole Qur\'an.')
    else:
        messages.error(request, ' '.join(e for errs in form.errors.values() for e in errs))
    return redirect('tahfiz:student', student_id=student.pk)


@staff_required
@require_POST
def remove_juz(request, student_id, pk):
    completion = get_object_or_404(JuzCompletion, pk=pk, student_id=student_id)
    if not can_edit_student(request.user, completion.student):
        messages.error(request, 'You can only update students in your own halaqat.')
        return redirect('portal:home')
    completion.delete()
    messages.success(request, f"Juz' {completion.juz} removed from {completion.student.full_name}'s completed list.")
    return redirect('tahfiz:student', student_id=student_id)


@staff_required
@require_POST
def delete_record(request, pk):
    record = get_object_or_404(HifzRecord.objects.select_related('student'), pk=pk)
    if not can_edit_student(request.user, record.student):
        messages.error(request, 'You can only update students in your own halaqat.')
        return redirect('portal:home')
    record.delete()
    messages.success(request, f'Deleted the record of {record.passage} for {record.student.full_name}.')
    nxt = request.POST.get('next', '')
    if nxt.startswith('/') and not nxt.startswith('//'):
        return redirect(nxt)
    return redirect('tahfiz:student', student_id=record.student_id)
