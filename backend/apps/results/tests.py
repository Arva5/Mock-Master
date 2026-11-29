from decimal import Decimal
import datetime
from django.test import TestCase, Client
from django.utils import timezone
from apps.exams.models import Exam, Subject, Topic
from apps.questions.models import Question, QuestionType, DifficultyLevel, PracticeSession, Bookmark
from apps.tests.models import MockTest, TestAttempt, TestResponse, ResponseStatus, AttemptStatus, TestType
from apps.tests.evaluation import (
    evaluate_mcq,
    evaluate_msq,
    evaluate_nat,
    evaluate_question_response,
    evaluate_attempt,
)


class EvaluationEngineAccuracyTests(TestCase):
    """
    Independent verification of the evaluation engine across MCQ, MSQ, and NAT.
    Uses independently calculated expected scores.
    """
    def setUp(self):
        self.exam = Exam.objects.create(name="GATE Computer Science", code="GATE-CSE")
        self.subject = Subject.objects.create(exam=self.exam, name="Theory of Computation", code="CS-TOC")
        self.topic = Topic.objects.create(subject=self.subject, name="Regular Expressions")

        # 1-Mark MCQ with 0.33 negative marking
        self.q_mcq_1 = Question.objects.create(
            subject=self.subject,
            topic=self.topic,
            question_text="Which language is regular?",
            question_type=QuestionType.MCQ,
            options=["L1", "L2", "L3", "L4"],
            correct_answer="B",
            marks=Decimal("1.00"),
            negative_marking=Decimal("0.33"),
        )

        # 2-Mark MCQ with 0.66 negative marking
        self.q_mcq_2 = Question.objects.create(
            subject=self.subject,
            topic=self.topic,
            question_text="Which automaton recognizes regular languages?",
            question_type=QuestionType.MCQ,
            options=["DFA", "PDA", "LBA", "TM"],
            correct_answer="A",
            marks=Decimal("2.00"),
            negative_marking=Decimal("0.66"),
        )

        # 2-Mark MSQ without negative marking
        self.q_msq = Question.objects.create(
            subject=self.subject,
            topic=self.topic,
            question_text="Which closure properties hold for regular languages?",
            question_type=QuestionType.MSQ,
            options=["Union", "Intersection", "Complement", "Subset"],
            correct_answer=["A", "B", "C"],
            marks=Decimal("2.00"),
            negative_marking=Decimal("0.00"),
        )

        # 2-Mark NAT with exact integer answer
        self.q_nat_exact = Question.objects.create(
            subject=self.subject,
            topic=self.topic,
            question_text="Minimum states in DFA accepting strings with even number of a's?",
            question_type=QuestionType.NAT,
            options=[],
            correct_answer=2,
            marks=Decimal("2.00"),
            negative_marking=Decimal("0.00"),
        )

        # 2-Mark NAT with range dictionary
        self.q_nat_range = Question.objects.create(
            subject=self.subject,
            topic=self.topic,
            question_text="Calculate the arrival probability value.",
            question_type=QuestionType.NAT,
            options=[],
            correct_answer={"min": 0.45, "max": 0.55},
            marks=Decimal("2.00"),
            negative_marking=Decimal("0.00"),
        )

        # 1-Mark NAT with tolerance dictionary
        self.q_nat_tol = Question.objects.create(
            subject=self.subject,
            topic=self.topic,
            question_text="Effective bandwidth in Mbps.",
            question_type=QuestionType.NAT,
            options=[],
            correct_answer={"value": 100.0, "tolerance": 0.5},
            marks=Decimal("1.00"),
            negative_marking=Decimal("0.00"),
        )

    def test_mcq_evaluation_correct_and_negative(self):
        # Correct 1-mark answer -> +1.00, neg: 0.00
        is_corr, marks, neg = evaluate_mcq(self.q_mcq_1, "B")
        self.assertTrue(is_corr)
        self.assertEqual(marks, Decimal("1.00"))
        self.assertEqual(neg, Decimal("0.00"))

        # Incorrect 1-mark answer -> 0.00 marks, neg: 0.33
        is_corr, marks, neg = evaluate_mcq(self.q_mcq_1, "C")
        self.assertFalse(is_corr)
        self.assertEqual(marks, Decimal("0.00"))
        self.assertEqual(neg, Decimal("0.33"))

        # Incorrect 2-mark answer -> 0.00 marks, neg: 0.66
        is_corr, marks, neg = evaluate_mcq(self.q_mcq_2, "D")
        self.assertFalse(is_corr)
        self.assertEqual(marks, Decimal("0.00"))
        self.assertEqual(neg, Decimal("0.66"))

        # Unanswered MCQ -> None, 0.00 marks, 0.00 neg
        is_corr, marks, neg = evaluate_mcq(self.q_mcq_1, None)
        self.assertIsNone(is_corr)
        self.assertEqual(marks, Decimal("0.00"))
        self.assertEqual(neg, Decimal("0.00"))

    def test_msq_evaluation_exact_partial_and_ordering(self):
        # Exact match in matching order
        is_corr, marks, neg = evaluate_msq(self.q_msq, ["A", "B", "C"])
        self.assertTrue(is_corr)
        self.assertEqual(marks, Decimal("2.00"))
        self.assertEqual(neg, Decimal("0.00"))

        # Order-insensitivity: reversed order ['C', 'A', 'B'] must also award full marks
        is_corr, marks, neg = evaluate_msq(self.q_msq, ["C", "A", "B"])
        self.assertTrue(is_corr)
        self.assertEqual(marks, Decimal("2.00"))

        # Partial correct: selecting only ['A', 'B'] awards 0 marks, no negative penalty
        is_corr, marks, neg = evaluate_msq(self.q_msq, ["A", "B"])
        self.assertFalse(is_corr)
        self.assertEqual(marks, Decimal("0.00"))
        self.assertEqual(neg, Decimal("0.00"))

        # Partial + incorrect: selecting ['A', 'D'] awards 0 marks
        is_corr, marks, neg = evaluate_msq(self.q_msq, ["A", "D"])
        self.assertFalse(is_corr)
        self.assertEqual(marks, Decimal("0.00"))

        # Unanswered MSQ
        is_corr, marks, neg = evaluate_msq(self.q_msq, [])
        self.assertIsNone(is_corr)

    def test_nat_evaluation_exact_range_and_tolerance(self):
        # Exact integer match
        is_corr, marks, neg = evaluate_nat(self.q_nat_exact, 2)
        self.assertTrue(is_corr)
        self.assertEqual(marks, Decimal("2.00"))

        # Decimal string equivalent "2.0"
        is_corr, marks, neg = evaluate_nat(self.q_nat_exact, "2.0")
        self.assertTrue(is_corr)

        # Incorrect value
        is_corr, marks, neg = evaluate_nat(self.q_nat_exact, 3)
        self.assertFalse(is_corr)
        self.assertEqual(marks, Decimal("0.00"))

        # Range dict: bounds [0.45, 0.55]
        self.assertTrue(evaluate_nat(self.q_nat_range, "0.50")[0])
        self.assertTrue(evaluate_nat(self.q_nat_range, "0.45")[0])
        self.assertTrue(evaluate_nat(self.q_nat_range, "0.55")[0])
        self.assertFalse(evaluate_nat(self.q_nat_range, "0.44")[0])
        self.assertFalse(evaluate_nat(self.q_nat_range, "0.56")[0])

        # Tolerance dict: 100.0 +- 0.5 -> [99.5, 100.5]
        self.assertTrue(evaluate_nat(self.q_nat_tol, "99.8")[0])
        self.assertTrue(evaluate_nat(self.q_nat_tol, "100.5")[0])
        self.assertFalse(evaluate_nat(self.q_nat_tol, "99.4")[0])
        self.assertFalse(evaluate_nat(self.q_nat_tol, "100.6")[0])


class TimerAndSubmissionLifecycleTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.exam = Exam.objects.create(name="GATE Computer Science", code="GATE-CSE")
        self.subject = Subject.objects.create(exam=self.exam, name="Algorithms", code="CS-ALGO")
        self.topic = Topic.objects.create(subject=self.subject, name="Sorting")

        self.q1 = Question.objects.create(
            subject=self.subject,
            topic=self.topic,
            question_text="Worst case complexity of Merge Sort?",
            question_type=QuestionType.MCQ,
            options=["O(n)", "O(n log n)", "O(n^2)", "O(log n)"],
            correct_answer="B",
            marks=Decimal("1.00"),
            negative_marking=Decimal("0.33"),
        )
        self.test = MockTest.objects.create(
            exam=self.exam,
            test_id="GATE-LIFECYCLE-01",
            title="Lifecycle Test",
            duration_mins=60,
            total_questions=1,
            total_marks=Decimal("1.00")
        )
        self.test.questions.add(self.q1)

    def test_prevention_of_answer_modification_after_submission(self):
        # Start test
        start_res = self.client.post('/api/tests/start/', data={"test_id": self.test.test_id}, content_type='application/json')
        att_id = start_res.json()['attempt_id']

        # Save an answer while in progress
        save_res = self.client.post(
            f'/api/tests/attempts/{att_id}/response/',
            data={"question_id": self.q1.id, "response_data": "B", "status": "ANSWERED"},
            content_type='application/json'
        )
        self.assertEqual(save_res.status_code, 200)

        # Submit test
        sub_res = self.client.post(f'/api/tests/attempts/{att_id}/submit/', data={}, content_type='application/json')
        self.assertEqual(sub_res.status_code, 200)

        # Attempt to modify response after submission - must return HTTP 400
        tamper_res = self.client.post(
            f'/api/tests/attempts/{att_id}/response/',
            data={"question_id": self.q1.id, "response_data": "A", "status": "ANSWERED"},
            content_type='application/json'
        )
        self.assertEqual(tamper_res.status_code, 400)
        self.assertIn("Cannot save response", tamper_res.json()['detail'])

        # Double submission - must return HTTP 400
        double_sub = self.client.post(f'/api/tests/attempts/{att_id}/submit/', data={}, content_type='application/json')
        self.assertEqual(double_sub.status_code, 400)

    def test_timer_expiration_blocks_late_submissions(self):
        # Create an attempt started 70 minutes ago for a 60-minute test
        past_time = timezone.now() - datetime.timedelta(minutes=70)
        attempt = TestAttempt.objects.create(
            test=self.test,
            exam=self.exam,
            status=AttemptStatus.IN_PROGRESS,
            duration_mins=60,
            time_remaining_seconds=0
        )
        TestAttempt.objects.filter(id=attempt.id).update(started_at=past_time)

        # Attempting to save a response after time has run out must trigger EXPIRED and HTTP 400
        res = self.client.post(
            f'/api/tests/attempts/{attempt.id}/response/',
            data={"question_id": self.q1.id, "response_data": "B", "status": "ANSWERED"},
            content_type='application/json'
        )
        self.assertEqual(res.status_code, 400)
        self.assertIn("expired", res.json()['detail'].lower())

        attempt.refresh_from_db()
        self.assertEqual(attempt.status, AttemptStatus.EXPIRED)


class DatabaseIntegrityAndCascadeTests(TestCase):
    def setUp(self):
        self.exam = Exam.objects.create(name="GATE Computer Science", code="GATE-CSE")
        self.subject = Subject.objects.create(exam=self.exam, name="Computer Networks", code="CS-CN")
        self.topic = Topic.objects.create(subject=self.subject, name="Routing Protocols")

        self.question = Question.objects.create(
            subject=self.subject,
            topic=self.topic,
            question_text="OSPF is an interior gateway protocol based on Dijkstra.",
            question_type=QuestionType.MCQ,
            options=["True", "False"],
            correct_answer="A",
            marks=Decimal("1.00"),
            negative_marking=Decimal("0.33"),
        )

    def test_bookmark_unique_constraint_enforced_by_database(self):
        Bookmark.objects.create(question=self.question)
        # Attempting direct duplicate create should raise IntegrityError
        from django.db import IntegrityError
        with self.assertRaises(IntegrityError):
            Bookmark.objects.create(question=self.question)

    def test_cascade_delete_exam_removes_children_safely(self):
        exam_id = self.exam.id
        q_id = self.question.id
        Bookmark.objects.create(question=self.question)

        # Deleting the exam cascades down to subjects, topics, questions, bookmarks
        self.exam.delete()

        self.assertFalse(Subject.objects.filter(exam_id=exam_id).exists())
        self.assertFalse(Question.objects.filter(id=q_id).exists())
        self.assertFalse(Bookmark.objects.filter(question_id=q_id).exists())
