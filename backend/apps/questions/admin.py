import json
from decimal import Decimal
from django import forms
from django.contrib import admin
from .models import Question, QuestionType, QuestionSet, PracticeSession, Bookmark


class LenientJSONFormField(forms.CharField):
    """
    A form field that gracefully accepts valid JSON or raw shorthand
    (e.g., bare letter A instead of "A", or comma-separated lists for MSQ).
    """
    def to_python(self, value):
        if value in self.empty_values:
            return None
        if isinstance(value, (dict, list, int, float, bool)):
            return value
        val_str = str(value).strip()
        try:
            return json.loads(val_str)
        except Exception:
            return val_str


class QuestionAdminForm(forms.ModelForm):
    options = LenientJSONFormField(
        required=False,
        widget=forms.Textarea(attrs={
            'rows': 5,
            'placeholder': (
                'MCQ/MSQ:\n'
                '["Option A", "Option B", "Option C", "Option D"]\n'
                'or\n'
                '[{"id": "A", "text": "Option A"}, {"id": "B", "text": "Option B"}, ...]\n\n'
                'NAT:\n'
                'Leave empty or []'
            )
        }),
        help_text="JSON list or dict of options for MCQ/MSQ. Leave empty for NAT."
    )
    correct_answer = LenientJSONFormField(
        required=True,
        widget=forms.TextInput(attrs={
            'placeholder': 'MCQ: "A" or A | MSQ: ["A", "C"] or A, C | NAT: 42.5 or {"min": 42.0, "max": 43.0}'
        }),
        help_text="Answer key: 'A' for MCQ, ['A', 'C'] for MSQ, number or range dict for NAT."
    )

    class Meta:
        model = Question
        fields = '__all__'
        widgets = {
            'question_text': forms.Textarea(attrs={'rows': 4, 'class': 'vLargeTextField'}),
            'explanation': forms.Textarea(attrs={'rows': 4, 'class': 'vLargeTextField'}),
        }

    def clean_options(self):
        data = self.cleaned_data.get('options')
        q_type = self.cleaned_data.get('question_type')
        if q_type == QuestionType.NAT:
            return []
        if not data:
            return []
        if isinstance(data, str):
            data_str = data.strip()
            if not data_str or data_str == '[]':
                return []
            try:
                return json.loads(data_str)
            except Exception as e:
                raise forms.ValidationError(f"Invalid JSON format for options: {e}")
        return data

    def clean_correct_answer(self):
        data = self.cleaned_data.get('correct_answer')
        q_type = self.cleaned_data.get('question_type')
        if data is None or data == '':
            return data

        # If data was submitted as a string from TextInput:
        if isinstance(data, str):
            raw = data.strip()
            # Attempt to decode as JSON first (e.g. "A", ["A", "C"], 42, {"min": 1, "max": 2})
            try:
                return json.loads(raw)
            except Exception:
                pass

            # If not standard JSON, parse shorthand safely
            if q_type == QuestionType.MCQ:
                return raw.upper()
            elif q_type == QuestionType.MSQ:
                items = [x.strip().upper() for x in raw.split(',') if x.strip()]
                return items
            elif q_type == QuestionType.NAT:
                try:
                    if '.' in raw:
                        return float(raw)
                    return int(raw)
                except ValueError:
                    return raw

        return data


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    form = QuestionAdminForm
    list_display = (
        'id',
        'get_short_text',
        'subject',
        'topic',
        'question_type',
        'difficulty',
        'marks',
        'negative_marking',
        'is_active',
    )
    list_filter = (
        'subject__exam',
        'subject',
        'question_type',
        'difficulty',
        'is_active',
    )
    search_fields = (
        'question_text',
        'explanation',
        'subject__name',
        'subject__code',
        'topic__name',
    )
    autocomplete_fields = ('subject', 'topic')
    ordering = ('-id',)
    fieldsets = (
        (
            'Curriculum Mapping',
            {
                'fields': ('subject', 'topic'),
                'description': 'Map this question to an Examination Subject and optional Topic.'
            }
        ),
        (
            'Question Content',
            {
                'fields': ('question_type', 'question_text', 'options', 'correct_answer', 'explanation'),
                'description': (
                    'Enter problem statement, options (for MCQ/MSQ), and correct answer key.<br>'
                    '<b>MCQ:</b> Single option key (e.g. <code>"A"</code>).<br>'
                    '<b>MSQ:</b> List of option keys (e.g. <code>["A", "C"]</code>).<br>'
                    '<b>NAT:</b> Numerical value (e.g. <code>42.5</code>) or range (e.g. <code>{"min": 42.0, "max": 43.0}</code>). Options should be empty.'
                )
            }
        ),
        (
            'Scoring & Calibration',
            {
                'fields': ('difficulty', 'marks', 'negative_marking', 'is_active'),
                'description': 'Configure marks awarded, negative marking penalty, and difficulty rating.'
            }
        ),
    )

    @admin.display(description='Question Text')
    def get_short_text(self, obj):
        if not obj.question_text:
            return '-'
        return (obj.question_text[:75] + '...') if len(obj.question_text) > 75 else obj.question_text


@admin.register(Bookmark)
class BookmarkAdmin(admin.ModelAdmin):
    list_display = ('id', 'question_id', 'get_subject', 'get_question_type', 'get_difficulty', 'created_at')
    list_filter = ('question__subject', 'question__question_type', 'question__difficulty', 'created_at')
    search_fields = ('question__question_text', 'question__subject__name', 'question__topic__name')
    readonly_fields = ('created_at',)

    @admin.display(description='Subject')
    def get_subject(self, obj):
        return obj.question.subject.name if obj.question and obj.question.subject else '-'

    @admin.display(description='Type')
    def get_question_type(self, obj):
        return obj.question.question_type if obj.question else '-'

    @admin.display(description='Difficulty')
    def get_difficulty(self, obj):
        return obj.question.difficulty if obj.question else '-'


@admin.register(QuestionSet)
class QuestionSetAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'set_type', 'subject', 'year', 'slot', 'verification_status', 'created_at')
    list_filter = ('set_type', 'subject__exam', 'year', 'slot', 'verification_status')
    search_fields = ('title', 'content', 'source')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(PracticeSession)
class PracticeSessionAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'session_type', 'difficulty', 'total_questions', 'marks_obtained', 'accuracy_percentage', 'created_at')
    list_filter = ('session_type', 'difficulty', 'created_at')
    search_fields = ('title',)
    readonly_fields = ('created_at',)

