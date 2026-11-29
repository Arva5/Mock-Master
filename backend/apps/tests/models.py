from decimal import Decimal
from django.db import models
from apps.exams.models import Exam
from apps.questions.models import Question


class TestType(models.TextChoices):
    FULL_LENGTH = 'Full-Length', 'Full-Length'
    CUSTOM = 'Custom', 'Custom'


class AttemptStatus(models.TextChoices):
    IN_PROGRESS = 'IN_PROGRESS', 'In Progress'
    SUBMITTED = 'SUBMITTED', 'Submitted'
    EXPIRED = 'EXPIRED', 'Expired'


class ResponseStatus(models.TextChoices):
    NOT_VISITED = 'NOT_VISITED', 'Not Visited'
    NOT_ANSWERED = 'NOT_ANSWERED', 'Not Answered'
    ANSWERED = 'ANSWERED', 'Answered'
    MARKED_FOR_REVIEW = 'MARKED_FOR_REVIEW', 'Marked for Review'
    ANSWERED_AND_MARKED_FOR_REVIEW = 'ANSWERED_AND_MARKED_FOR_REVIEW', 'Answered and Marked for Review'


class MockTest(models.Model):
    """
    Standard or Custom Mock Test model associated with an Exam.
    Multi-exam ready.
    """
    exam = models.ForeignKey(
        Exam,
        on_delete=models.CASCADE,
        related_name='mock_tests',
        help_text="Associated examination (e.g. GATE-CSE)."
    )
    test_id = models.CharField(
        max_length=50,
        unique=True,
        db_index=True,
        help_text="Unique test identifier (e.g. GATE-FLT-01, GATE-CST-101)."
    )
    title = models.CharField(max_length=200)
    test_type = models.CharField(
        max_length=50,
        choices=TestType.choices,
        default=TestType.FULL_LENGTH
    )
    duration_mins = models.PositiveIntegerField(default=180)
    total_questions = models.PositiveIntegerField(default=65)
    total_marks = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        default=Decimal('100.00')
    )
    difficulty = models.CharField(max_length=50, default='Moderate to Hard')
    overview = models.TextField(blank=True, default='')
    marking_scheme = models.TextField(blank=True, default='')
    instructions = models.JSONField(default=list, blank=True)
    questions = models.ManyToManyField(
        Question,
        blank=True,
        related_name='mock_tests'
    )
    is_active = models.BooleanField(default=True, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Mock Test"
        verbose_name_plural = "Mock Tests"
        ordering = ['test_id']

    def __str__(self):
        return f"{self.test_id} - {self.title} ({self.exam.code})"


class TestAttempt(models.Model):
    """
    Records an individual student attempt on a Mock Test.
    Supports multiple attempts without authentication.
    """
    test = models.ForeignKey(
        MockTest,
        on_delete=models.CASCADE,
        related_name='attempts'
    )
    exam = models.ForeignKey(
        Exam,
        on_delete=models.CASCADE,
        related_name='test_attempts'
    )
    status = models.CharField(
        max_length=20,
        choices=AttemptStatus.choices,
        default=AttemptStatus.IN_PROGRESS,
        db_index=True
    )
    duration_mins = models.PositiveIntegerField(default=180)
    time_remaining_seconds = models.IntegerField(default=10800)
    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    total_marks_available = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        default=Decimal('0.00'),
        help_text="Total marks available in this examination."
    )
    marks_obtained = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        default=Decimal('0.00'),
        help_text="Net marks scored by candidate (positive marks minus penalties)."
    )
    total_questions = models.PositiveIntegerField(default=0)
    correct_count = models.PositiveIntegerField(default=0)
    incorrect_count = models.PositiveIntegerField(default=0)
    unanswered_count = models.PositiveIntegerField(default=0)
    attempted_count = models.PositiveIntegerField(default=0)
    accuracy_percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=Decimal('0.00'),
        help_text="Accuracy percentage (correct / attempted * 100)."
    )
    is_evaluated = models.BooleanField(default=False, db_index=True)
    evaluated_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = "Test Attempt"
        verbose_name_plural = "Test Attempts"
        ordering = ['-started_at']

    def __str__(self):
        return f"Attempt #{self.id} on {self.test.test_id} [{self.status}]"


class TestResponse(models.Model):
    """
    Tracks real-time candidate answers and palette status for each question in an attempt.
    """
    attempt = models.ForeignKey(
        TestAttempt,
        on_delete=models.CASCADE,
        related_name='responses'
    )
    question = models.ForeignKey(
        Question,
        on_delete=models.CASCADE,
        related_name='test_responses'
    )
    question_order = models.PositiveIntegerField(default=1)
    response_data = models.JSONField(null=True, blank=True)
    status = models.CharField(
        max_length=40,
        choices=ResponseStatus.choices,
        default=ResponseStatus.NOT_VISITED,
        db_index=True
    )
    is_correct = models.BooleanField(
        null=True,
        blank=True,
        help_text="True if response is correct, False if incorrect, None if unattempted."
    )
    marks_obtained = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=Decimal('0.00'),
        help_text="Positive marks awarded."
    )
    negative_marks_applied = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=Decimal('0.00'),
        help_text="Negative marks deducted."
    )
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Test Response"
        verbose_name_plural = "Test Responses"
        ordering = ['attempt', 'question_order']
        constraints = [
            models.UniqueConstraint(
                fields=['attempt', 'question'],
                name='unique_question_per_attempt'
            )
        ]

    def __str__(self):
        return f"Attempt #{self.attempt_id} - Q{self.question_order} ({self.status})"
