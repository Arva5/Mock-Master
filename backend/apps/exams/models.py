from django.db import models
from django.core.exceptions import ValidationError


class Exam(models.Model):
    """
    Represents an examination (e.g. GATE CSE, GATE DA, CAT, JEE Main).
    Multi-exam ready: No exam-specific logic is hardcoded.
    """
    name = models.CharField(
        max_length=150,
        unique=True,
        help_text="Full name of the examination (e.g. Graduate Aptitude Test in Engineering - CSE)."
    )
    code = models.CharField(
        max_length=50,
        unique=True,
        db_index=True,
        help_text="Unique exam code identifier (e.g. GATE-CSE, CAT, JEE-MAIN)."
    )
    description = models.TextField(
        blank=True,
        default="",
        help_text="Detailed overview or syllabus description of the examination."
    )
    is_active = models.BooleanField(
        default=True,
        help_text="Designates whether this examination is active and available."
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Exam"
        verbose_name_plural = "Exams"
        ordering = ["code"]

    def __str__(self):
        return f"{self.name} ({self.code})"

    def clean(self):
        super().clean()
        if self.name:
            self.name = self.name.strip()
        if self.code:
            self.code = self.code.strip().upper()
        if not self.name:
            raise ValidationError({'name': 'Exam name cannot be empty.'})
        if not self.code:
            raise ValidationError({'code': 'Exam code cannot be empty.'})

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    @property
    def total_subjects(self):
        return self.subjects.count()

    @property
    def total_questions(self):
        from apps.questions.models import Question
        return Question.objects.filter(subject__exam=self, is_active=True).count()


class Subject(models.Model):
    """
    Represents an academic subject/discipline within an examination
    (e.g. Operating Systems, Data Structures & Algorithms, Computer Networks).
    """
    exam = models.ForeignKey(
        Exam,
        on_delete=models.CASCADE,
        related_name="subjects",
        help_text="Associated examination."
    )
    name = models.CharField(
        max_length=150,
        help_text="Name of the subject (e.g. Operating Systems)."
    )
    code = models.CharField(
        max_length=50,
        blank=True,
        default="",
        help_text="Optional subject code (e.g. CS-02)."
    )
    description = models.TextField(
        blank=True,
        default="",
        help_text="Optional description or syllabus outline for this subject."
    )
    order = models.PositiveIntegerField(
        default=0,
        help_text="Display/sequence order within the exam syllabus."
    )
    is_active = models.BooleanField(
        default=True,
        help_text="Designates whether this subject is active."
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Subject"
        verbose_name_plural = "Subjects"
        ordering = ["exam", "order", "name"]
        constraints = [
            models.UniqueConstraint(
                fields=["exam", "name"],
                name="unique_subject_per_exam"
            )
        ]

    def __str__(self):
        return f"{self.name} ({self.exam.code})"

    def clean(self):
        super().clean()
        if self.name:
            self.name = self.name.strip()
        if self.code:
            self.code = self.code.strip()
        if not self.name:
            raise ValidationError({'name': 'Subject name cannot be empty.'})

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    @property
    def total_topics(self):
        return self.topics.count()

    @property
    def total_questions(self):
        return self.questions.count()


class Topic(models.Model):
    """
    Represents a specific syllabus topic within a Subject
    (e.g. Virtual Memory, CPU Scheduling, Synchronization).
    """
    subject = models.ForeignKey(
        Subject,
        on_delete=models.CASCADE,
        related_name="topics",
        help_text="Associated subject."
    )
    name = models.CharField(
        max_length=150,
        help_text="Topic name (e.g. Virtual Memory)."
    )
    description = models.TextField(
        blank=True,
        default="",
        help_text="Optional topic notes or syllabus guidelines."
    )
    order = models.PositiveIntegerField(
        default=0,
        help_text="Display/sequence order within the subject."
    )
    is_active = models.BooleanField(
        default=True,
        help_text="Designates whether this topic is active."
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Topic"
        verbose_name_plural = "Topics"
        ordering = ["subject", "order", "name"]
        constraints = [
            models.UniqueConstraint(
                fields=["subject", "name"],
                name="unique_topic_per_subject"
            )
        ]

    def __str__(self):
        return f"{self.name} ({self.subject.name})"

    def clean(self):
        super().clean()
        if self.name:
            self.name = self.name.strip()
        if not self.name:
            raise ValidationError({'name': 'Topic name cannot be empty.'})

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    @property
    def total_questions(self):
        return self.questions.count()
