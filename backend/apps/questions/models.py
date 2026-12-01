from decimal import Decimal
import json
from django.db import models
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from apps.exams.models import Exam, Subject, Topic

# Export for clean modular imports
__all__ = [
    'Exam',
    'Subject',
    'Topic',
    'QuestionType',
    'VerificationStatus',
    'DifficultyLevel',
    'QuestionSet',
    'Question',
    'PracticeSession',
    'Bookmark',
]


class QuestionType(models.TextChoices):
    MCQ = 'MCQ', 'Multiple Choice Question (MCQ)'
    MSQ = 'MSQ', 'Multiple Select Question (MSQ)'
    NAT = 'NAT', 'Numerical Answer Type (NAT)'
    TITA = 'TITA', 'Type In The Answer (TITA)'


class VerificationStatus(models.TextChoices):
    VERIFIED = 'VERIFIED', 'Verified'
    PENDING_REVIEW = 'PENDING_REVIEW', 'Pending Review'
    FLAGGED = 'FLAGGED', 'Flagged'


class DifficultyLevel(models.TextChoices):
    EASY = 'EASY', 'Easy'
    MEDIUM = 'MEDIUM', 'Medium'
    HARD = 'HARD', 'Hard'


def extract_option_identifiers(options):
    """
    Extract possible identifier keys and text values from options data.
    Returns: (keys_set, values_set)
    """
    keys = set()
    values = set()

    if isinstance(options, dict):
        for k, v in options.items():
            keys.add(str(k).strip().upper())
            if isinstance(v, str):
                values.add(v.strip().lower())
    elif isinstance(options, (list, tuple)):
        for idx, item in enumerate(options):
            # Letter representation: 0 -> A, 1 -> B, etc.
            letter = chr(65 + idx) if idx < 26 else str(idx)
            keys.add(letter)
            keys.add(str(idx))
            keys.add(str(idx + 1))

            if isinstance(item, dict):
                for id_key in ('id', 'key', 'code', 'label'):
                    if id_key in item and item[id_key] is not None:
                        keys.add(str(item[id_key]).strip().upper())
                if 'text' in item and isinstance(item['text'], str):
                    values.add(item['text'].strip().lower())
            elif isinstance(item, str):
                values.add(item.strip().lower())

    return keys, values


class QuestionSet(models.Model):
    """
    Groups linked questions sharing a stimulus, such as Reading Comprehension (RC)
    passages or Data Interpretation & Logical Reasoning (DILR) caselets/tables.
    """
    subject = models.ForeignKey(
        Subject,
        on_delete=models.CASCADE,
        related_name="question_sets",
        help_text="Associated subject discipline."
    )
    title = models.CharField(
        max_length=255,
        blank=True,
        default="",
        help_text="Title or label for this set (e.g. Reading Comprehension 1, DILR Caselet 2)."
    )
    content = models.TextField(
        help_text="Passage text, data table, graph description, or caselet context."
    )
    set_type = models.CharField(
        max_length=50,
        default="GENERAL",
        help_text="Type of set: RC, DILR, CASELET, etc."
    )
    year = models.PositiveIntegerField(
        null=True,
        blank=True,
        db_index=True,
        help_text="Exam year (e.g. 2023, 2024, 2025)."
    )
    slot = models.PositiveIntegerField(
        null=True,
        blank=True,
        db_index=True,
        help_text="Exam session slot (e.g. 1, 2, 3)."
    )
    source = models.CharField(
        max_length=150,
        blank=True,
        default="",
        help_text="Source identifier (e.g. CAT 2024 Slot 1)."
    )
    verification_status = models.CharField(
        max_length=30,
        choices=VerificationStatus.choices,
        default=VerificationStatus.VERIFIED,
        blank=True,
        db_index=True
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Question Set"
        verbose_name_plural = "Question Sets"
        ordering = ["year", "slot", "id"]

    def __str__(self):
        return f"[{self.set_type}] {self.title or f'Set #{self.id}'} ({self.source})"


class Question(models.Model):
    """
    Question Bank Model supporting multiple examination patterns:
    - MCQ: Multiple Choice Question (single correct answer)
    - MSQ: Multiple Select Question (one or more correct answers)
    - NAT: Numerical Answer Type (numerical value or acceptable range)
    - TITA: Type In The Answer / Non-MCQ (string or numerical entry)
    """
    subject = models.ForeignKey(
        Subject,
        on_delete=models.CASCADE,
        related_name="questions",
        help_text="Associated subject discipline."
    )
    topic = models.ForeignKey(
        Topic,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="questions",
        help_text="Associated topic within the subject (optional)."
    )
    question_set = models.ForeignKey(
        QuestionSet,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="questions",
        help_text="Linked stimulus set or reading comprehension passage."
    )
    set_order = models.PositiveIntegerField(
        default=1,
        blank=True,
        help_text="Sequence order of the question within the QuestionSet."
    )
    question_text = models.TextField(
        help_text="Full question text or problem statement."
    )
    question_type = models.CharField(
        max_length=10,
        choices=QuestionType.choices,
        default=QuestionType.MCQ,
        db_index=True,
        help_text="Type of question: MCQ, MSQ, NAT, or TITA."
    )
    options = models.JSONField(
        default=list,
        blank=True,
        help_text=(
            "List or dict of options for MCQ/MSQ (e.g. ['Option A', 'Option B', ...] or "
            "[{'id': 'A', 'text': 'Option A'}, ...]). Leave empty for NAT."
        )
    )
    correct_answer = models.JSONField(
        help_text=(
            "Correct answer: string key ('A') for MCQ; list of keys (['A', 'C']) for MSQ; "
            "number (42.5) or range dict ({'min': 42.0, 'max': 43.0}) for NAT."
        )
    )
    explanation = models.TextField(
        blank=True,
        default="",
        help_text="Detailed solution, formula derivation, or conceptual explanation."
    )
    difficulty = models.CharField(
        max_length=20,
        choices=DifficultyLevel.choices,
        default=DifficultyLevel.MEDIUM,
        db_index=True,
        help_text="Calibrated difficulty level."
    )
    marks = models.DecimalField(
        max_digits=4,
        decimal_places=2,
        default=Decimal("1.00"),
        validators=[MinValueValidator(Decimal("0.01"))],
        help_text="Positive marks awarded for a correct response (e.g. 1.00, 2.00)."
    )
    negative_marking = models.DecimalField(
        max_digits=4,
        decimal_places=2,
        default=Decimal("0.00"),
        validators=[MinValueValidator(Decimal("0.00"))],
        help_text="Marks deducted for an incorrect response (e.g. 0.33, 0.66, 0.00)."
    )
    is_active = models.BooleanField(
        default=True,
        db_index=True,
        help_text="Designates whether this question is active in question bank."
    )
    year = models.PositiveIntegerField(
        null=True,
        blank=True,
        db_index=True,
        help_text="Examination year."
    )
    slot = models.PositiveIntegerField(
        null=True,
        blank=True,
        db_index=True,
        help_text="Examination slot."
    )
    source = models.CharField(
        max_length=150,
        blank=True,
        default="",
        help_text="Source citation / exam paper."
    )
    verification_status = models.CharField(
        max_length=30,
        choices=VerificationStatus.choices,
        default=VerificationStatus.VERIFIED,
        blank=True,
        db_index=True,
        help_text="Answer key and question verification status."
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Question"
        verbose_name_plural = "Questions"
        ordering = ["-id"]
        indexes = [
            models.Index(fields=["subject", "question_type"]),
            models.Index(fields=["subject", "difficulty"]),
            models.Index(fields=["is_active", "question_type"]),
        ]

    def __str__(self):
        snippet = (self.question_text[:60] + "...") if len(self.question_text) > 60 else self.question_text
        return f"[{self.question_type}] {snippet}"

    # Convenience aliases
    @property
    def text(self):
        return self.question_text

    @text.setter
    def text(self, value):
        self.question_text = value

    @property
    def negative_marks(self):
        return self.negative_marking

    @negative_marks.setter
    def negative_marks(self, value):
        self.negative_marking = value

    @property
    def exam(self):
        return self.subject.exam if self.subject else None

    @property
    def has_negative_marking(self):
        return bool(self.negative_marking and self.negative_marking > Decimal("0.00"))

    def clean(self):
        super().clean()

        # 1. Question text validation
        if self.question_text:
            self.question_text = self.question_text.strip()
        if not self.question_text or len(self.question_text) < 5:
            raise ValidationError({'question_text': 'Question text cannot be blank and must contain at least 5 characters.'})

        # 2. Topic and Subject validation (Ensure question belongs to valid exam, subject, and topic)
        if not self.topic_id and not self.topic:
            raise ValidationError({'topic': 'A question must belong to a valid topic.'})

        if not self.subject_id and not self.subject:
            if self.topic:
                self.subject = self.topic.subject
            else:
                raise ValidationError({'subject': 'A question must belong to a valid subject.'})

        if self.topic:
            if self.subject_id and self.topic.subject_id != self.subject_id:
                raise ValidationError({
                    'topic': f"Topic '{self.topic.name}' does not belong to subject '{self.subject.name}'."
                })
            elif not self.subject_id:
                self.subject = self.topic.subject

        if self.subject:
            if not getattr(self.subject, 'exam_id', None) and not getattr(self.subject, 'exam', None):
                raise ValidationError({'subject': 'The selected subject must belong to a valid exam.'})

        # 3. Marks & Negative Marking validation
        if self.marks is not None and self.marks <= Decimal("0.00"):
            raise ValidationError({'marks': 'Marks awarded must be greater than 0.'})

        if self.negative_marking is not None:
            if self.negative_marking < Decimal("0.00"):
                raise ValidationError({'negative_marking': 'Negative marking deduction cannot be negative.'})
            if self.marks is not None and self.negative_marking > self.marks:
                raise ValidationError({
                    'negative_marking': (
                        f"Negative marking penalty ({self.negative_marking}) cannot exceed positive marks ({self.marks})."
                    )
                })

        # 4. Normalize difficulty
        if self.difficulty:
            diff_upper = str(self.difficulty).strip().upper()
            if diff_upper in ('MODERATE', 'MED'):
                self.difficulty = DifficultyLevel.MEDIUM
            elif diff_upper in DifficultyLevel.values:
                self.difficulty = diff_upper

        # 5. Question Type specific validation
        if self.question_type == QuestionType.NAT:
            self._validate_nat()
        elif self.question_type == QuestionType.TITA:
            self._validate_tita()
        elif self.question_type == QuestionType.MCQ:
            self._validate_mcq()
        elif self.question_type == QuestionType.MSQ:
            self._validate_msq()

    def _validate_tita(self):
        # TITA (Type In The Answer / Non-MCQ) questions cannot have options
        self.options = []
        if self.correct_answer is None or str(self.correct_answer).strip() == "":
            raise ValidationError({'correct_answer': 'Correct answer is required for TITA questions.'})
        # For TITA, negative marking is always 0
        if self.negative_marking is None or self.negative_marking != Decimal("0.00"):
            self.negative_marking = Decimal("0.00")

    def _validate_nat(self):
        # NAT questions must not have options
        if self.options and (isinstance(self.options, (list, dict)) and len(self.options) > 0):
            raise ValidationError({'options': 'NAT (Numerical Answer Type) questions cannot have options.'})
        self.options = []

        if self.correct_answer is None or self.correct_answer == "":
            raise ValidationError({'correct_answer': 'Correct answer is required for NAT questions.'})

        # Numerical value check
        if isinstance(self.correct_answer, (int, float, Decimal)):
            return

        if isinstance(self.correct_answer, str):
            try:
                float(self.correct_answer)
                return
            except ValueError:
                pass

        if isinstance(self.correct_answer, dict):
            # Range check: e.g. {'min': 10, 'max': 12} or {'from': 10, 'to': 12} or {'value': 10}
            min_val = self.correct_answer.get('min', self.correct_answer.get('from'))
            max_val = self.correct_answer.get('max', self.correct_answer.get('to'))
            if min_val is not None and max_val is not None:
                try:
                    f_min = float(min_val)
                    f_max = float(max_val)
                    if f_min > f_max:
                        raise ValidationError({
                            'correct_answer': f"NAT range error: min ({f_min}) cannot be greater than max ({f_max})."
                        })
                    return
                except (ValueError, TypeError):
                    raise ValidationError({'correct_answer': 'NAT range min and max values must be numbers.'})
            elif 'value' in self.correct_answer:
                try:
                    float(self.correct_answer['value'])
                    return
                except (ValueError, TypeError):
                    raise ValidationError({'correct_answer': 'NAT value must be a valid number.'})

        raise ValidationError({
            'correct_answer': (
                "NAT correct answer must be a valid number (e.g. 42 or 42.5) or a numerical range dict "
                "(e.g. {'min': 42.0, 'max': 43.0})."
            )
        })

    def _validate_mcq(self):
        if not self.options or (isinstance(self.options, (list, dict)) and len(self.options) < 2):
            raise ValidationError({'options': 'MCQ questions must have at least 2 options.'})

        # Ensure options are distinct
        if isinstance(self.options, list):
            texts = []
            for opt in self.options:
                val = opt.get('text', '') if isinstance(opt, dict) else str(opt)
                texts.append(str(val).strip().lower())
            if len(texts) != len(set(texts)):
                raise ValidationError({'options': 'MCQ options must be distinct; duplicate options are not allowed.'})

        if self.correct_answer is None or self.correct_answer == "" or self.correct_answer == []:
            raise ValidationError({'correct_answer': 'Correct answer is required for MCQ questions.'})

        # If passed as single-element list, normalize
        if isinstance(self.correct_answer, list):
            if len(self.correct_answer) == 1:
                self.correct_answer = self.correct_answer[0]
            else:
                raise ValidationError({
                    'correct_answer': 'MCQ questions must have only one correct answer. Use MSQ for multiple answers.'
                })

        keys, values = extract_option_identifiers(self.options)
        ans_str = str(self.correct_answer).strip()
        ans_upper = ans_str.upper()
        ans_lower = ans_str.lower()

        if keys and (ans_upper not in keys and ans_lower not in values):
            raise ValidationError({
                'correct_answer': (
                    f"Correct answer '{self.correct_answer}' does not match any valid option key or option text."
                )
            })

    def _validate_msq(self):
        if not self.options or (isinstance(self.options, (list, dict)) and len(self.options) < 2):
            raise ValidationError({'options': 'MSQ questions must have at least 2 options.'})

        # Ensure options are distinct
        if isinstance(self.options, list):
            texts = []
            for opt in self.options:
                val = opt.get('text', '') if isinstance(opt, dict) else str(opt)
                texts.append(str(val).strip().lower())
            if len(texts) != len(set(texts)):
                raise ValidationError({'options': 'MSQ options must be distinct; duplicate options are not allowed.'})

        if self.correct_answer is None or self.correct_answer == "":
            raise ValidationError({'correct_answer': 'Correct answer is required for MSQ questions.'})

        # Normalize string if comma separated
        if isinstance(self.correct_answer, str):
            self.correct_answer = [k.strip().upper() for k in self.correct_answer.split(',') if k.strip()]

        if not isinstance(self.correct_answer, (list, tuple)):
            raise ValidationError({
                'correct_answer': 'MSQ correct answer must be a list of option identifiers (e.g. ["A", "C"]).'
            })

        if len(self.correct_answer) == 0:
            raise ValidationError({'correct_answer': 'MSQ must have at least one correct option specified.'})

        # Ensure no duplicates in correct_answer
        clean_keys = [str(k).strip().upper() for k in self.correct_answer]
        if len(clean_keys) != len(set(clean_keys)):
            raise ValidationError({'correct_answer': 'MSQ correct answer list must not contain duplicate keys.'})

        keys, values = extract_option_identifiers(self.options)
        if keys:
            for item in self.correct_answer:
                k_str = str(item).strip()
                if k_str.upper() not in keys and k_str.lower() not in values:
                    raise ValidationError({
                        'correct_answer': f"Correct answer key '{item}' does not match any available option."
                    })

    def save(self, *args, **kwargs):
        if self.topic and not self.subject_id:
            self.subject = self.topic.subject
        self.full_clean()
        super().save(*args, **kwargs)


class PracticeSession(models.Model):
    """
    Records an interactive or timed practice session.
    Kept separate from formal mock-test attempts and history.
    """
    exam = models.ForeignKey(
        Exam,
        on_delete=models.CASCADE,
        related_name='practice_sessions'
    )
    title = models.CharField(max_length=200)
    session_type = models.CharField(max_length=50, default='Subject Practice')
    difficulty = models.CharField(max_length=20, default='Mixed')
    total_questions = models.PositiveIntegerField(default=10)
    time_limit_mins = models.PositiveIntegerField(default=0)
    time_spent_seconds = models.PositiveIntegerField(default=0)
    total_marks_available = models.DecimalField(max_digits=6, decimal_places=2, default=Decimal('0.00'))
    marks_obtained = models.DecimalField(max_digits=6, decimal_places=2, default=Decimal('0.00'))
    accuracy_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=Decimal('0.00'))
    correct_count = models.PositiveIntegerField(default=0)
    incorrect_count = models.PositiveIntegerField(default=0)
    unanswered_count = models.PositiveIntegerField(default=0)
    attempted_count = models.PositiveIntegerField(default=0)
    session_data = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Practice Session"
        verbose_name_plural = "Practice Sessions"
        ordering = ['-created_at']

    def __str__(self):
        return f"Practice #{self.id}: {self.title} ({self.marks_obtained}/{self.total_marks_available})"


class Bookmark(models.Model):
    """
    Stores a bookmarked question.
    Local single-user application, persisted in SQLite across application restarts.
    Prevents duplicate bookmarks using a unique database constraint.
    """
    question = models.ForeignKey(
        Question,
        on_delete=models.CASCADE,
        related_name='bookmarks'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Bookmark"
        verbose_name_plural = "Bookmarks"
        ordering = ['-created_at']
        constraints = [
            models.UniqueConstraint(fields=['question'], name='unique_question_bookmark')
        ]

    def __str__(self):
        return f"Bookmark #{self.id}: Question #{self.question_id} ({self.question.question_type})"


