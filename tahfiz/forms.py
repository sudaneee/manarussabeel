from django import forms

from tahfiz.models import HifzRecord, JuzCompletion


class HifzRecordForm(forms.ModelForm):
    class Meta:
        model = HifzRecord
        fields = ['date', 'kind', 'surah', 'from_ayah', 'to_ayah', 'rating', 'mistakes', 'notes']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}),
            'from_ayah': forms.NumberInput(attrs={'min': 1, 'placeholder': 'From'}),
            'to_ayah': forms.NumberInput(attrs={'min': 1, 'placeholder': 'To'}),
            'mistakes': forms.NumberInput(attrs={'min': 0}),
            'notes': forms.TextInput(attrs={'placeholder': 'Optional note for the parent'}),
        }


class JuzCompletionForm(forms.ModelForm):
    class Meta:
        model = JuzCompletion
        fields = ['juz', 'date_completed', 'score', 'notes']
        widgets = {
            'date_completed': forms.DateInput(attrs={'type': 'date'}),
            'score': forms.NumberInput(attrs={'min': 0, 'max': 100, 'placeholder': 'Out of 100'}),
        }

    def __init__(self, *args, student=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.student = student
        if student is not None:
            done = set(student.juz_completions.values_list('juz', flat=True))
            self.fields['juz'].choices = [c for c in self.fields['juz'].choices if c[0] not in done]

    def clean_score(self):
        score = self.cleaned_data.get('score')
        if score is not None and score > 100:
            raise forms.ValidationError('Score is out of 100.')
        return score
