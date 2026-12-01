from decimal import Decimal
from django.test import TestCase
from apps.exams.models import Exam, Subject, Topic
from apps.questions.models import Question, QuestionSet, QuestionType, VerificationStatus, DifficultyLevel
from apps.tests.models import MockTest, TestAttempt, AttemptStatus
from apps.tests.evaluation import evaluate_tita, evaluate_question_response
from apps.tests.views import ensure_mock_test, select_cat_flt_questions


class CATArchitectureTests(TestCase):
    def setUp(self):
        # 1. Register CAT Exam and Subjects
        self.cat_exam = Exam.objects.create(
            name="Common Admission Test",
            code="CAT",
            is_active=True
        )
        self.varc = Subject.objects.create(exam=self.cat_exam, name="Verbal Ability & Reading Comprehension", code="VARC")
        self.dilr = Subject.objects.create(exam=self.cat_exam, name="Data Interpretation & Logical Reasoning", code="DILR")
        self.qa = Subject.objects.create(exam=self.cat_exam, name="Quantitative Ability", code="QA")

        self.varc_topic = Topic.objects.create(subject=self.varc, name="Reading Comprehension")
        self.qa_topic = Topic.objects.create(subject=self.qa, name="Arithmetic")

        # 2. Register GATE Exam for isolation tests
        self.gate_exam = Exam.objects.create(
            name="Graduate Aptitude Test in Engineering - CSE",
            code="GATE-CSE",
            is_active=True
        )
        self.gate_ga = Subject.objects.create(exam=self.gate_exam, name="General Aptitude", code="GA")
        self.gate_topic = Topic.objects.create(subject=self.gate_ga, name="Verbal Ability")

        # 3. Create Sample RC QuestionSet and linked questions
        self.rc_set = QuestionSet.objects.create(
            subject=self.varc,
            title="Sample RC Passage",
            content="Sample Reading Comprehension passage text.",
            set_type="RC",
            year=2024,
            slot=1,
            source="CAT 2024 Slot 1",
            verification_status=VerificationStatus.VERIFIED
        )
        self.rc_questions = []
        for i in range(1, 5):
            q = Question.objects.create(
                subject=self.varc,
                topic=self.varc_topic,
                question_set=self.rc_set,
                set_order=i,
                question_text=f"RC Question {i}",
                question_type=QuestionType.MCQ,
                options=[{'id': 'A', 'text': 'Option A'}, {'id': 'B', 'text': 'Option B'}],
                correct_answer='A',
                marks=Decimal("3.00"),
                negative_marking=Decimal("1.00"),
                year=2024,
                slot=1,
                verification_status=VerificationStatus.VERIFIED
            )
            self.rc_questions.append(q)

        # 4. Create Sample TITA Question
        self.tita_q = Question.objects.create(
            subject=self.qa,
            topic=self.qa_topic,
            question_text="Sample TITA Question",
            question_type=QuestionType.TITA,
            correct_answer="42",
            marks=Decimal("3.00"),
            negative_marking=Decimal("0.00"),
            year=2025,
            slot=2,
            verification_status=VerificationStatus.VERIFIED
        )

    def test_question_set_linking(self):
        """Verify QuestionSet correctly associates and orders linked questions."""
        self.assertEqual(self.rc_set.questions.count(), 4)
        orders = list(self.rc_set.questions.values_list('set_order', flat=True).order_by('set_order'))
        self.assertEqual(orders, [1, 2, 3, 4])

    def test_tita_marking_evaluation(self):
        """Verify TITA scoring: +3 for exact match, 0 for incorrect (no negative penalty)."""
        # Correct answer
        is_corr, marks, neg = evaluate_tita(self.tita_q, "42")
        self.assertTrue(is_corr)
        self.assertEqual(marks, Decimal("3.00"))
        self.assertEqual(neg, Decimal("0.00"))

        # Incorrect answer
        is_corr, marks, neg = evaluate_tita(self.tita_q, "99")
        self.assertFalse(is_corr)
        self.assertEqual(marks, Decimal("0.00"))
        self.assertEqual(neg, Decimal("0.00"))

        # Blank answer
        is_corr, marks, neg = evaluate_tita(self.tita_q, "")
        self.assertIsNone(is_corr)
        self.assertEqual(marks, Decimal("0.00"))
        self.assertEqual(neg, Decimal("0.00"))

    def test_tita_cleaning_and_validation(self):
        """Verify TITA validation enforces empty options and zero negative marking."""
        q = Question(
            subject=self.qa,
            topic=self.qa_topic,
            question_text="Another TITA",
            question_type=QuestionType.TITA,
            options=[{'id': 'A', 'text': 'Should be cleared'}],
            correct_answer="15",
            marks=Decimal("3.00"),
            negative_marking=Decimal("1.00"),
        )
        q.full_clean()
        self.assertEqual(q.options, [])
        self.assertEqual(q.negative_marking, Decimal("0.00"))

    def test_gate_and_cat_isolation(self):
        """Verify GATE and CAT question banks remain completely isolated."""
        gate_q = Question.objects.create(
            subject=self.gate_ga,
            topic=self.gate_topic,
            question_text="GATE GA Question",
            question_type=QuestionType.MCQ,
            options=[{'id': 'A', 'text': 'Opt A'}, {'id': 'B', 'text': 'Opt B'}],
            correct_answer='A',
            marks=Decimal("1.00"),
            negative_marking=Decimal("0.33")
        )
        cat_qs = Question.objects.filter(subject__exam=self.cat_exam)
        gate_qs = Question.objects.filter(subject__exam=self.gate_exam)

        self.assertNotIn(gate_q, cat_qs)
        self.assertNotIn(self.tita_q, gate_qs)
        self.assertEqual(cat_qs.filter(subject__exam=self.gate_exam).count(), 0)
