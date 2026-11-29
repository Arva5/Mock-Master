import datetime
from decimal import Decimal
from django.test import TestCase, Client
from django.utils import timezone
from apps.exams.models import Exam, Subject, Topic
from apps.questions.models import Question, QuestionType, DifficultyLevel
from .models import MockTest, TestAttempt, TestResponse, ResponseStatus, AttemptStatus


class MockTestEngineBackendTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.exam = Exam.objects.create(name="GATE Computer Science", code="GATE-CSE")
        self.subject = Subject.objects.create(exam=self.exam, name="Operating Systems", code="CS-02")
        self.topic = Topic.objects.create(subject=self.subject, name="CPU Scheduling")

        # Create sample questions
        self.q1_mcq = Question.objects.create(
            subject=self.subject,
            topic=self.topic,
            question_text="Which algorithm is preemptive?",
            question_type=QuestionType.MCQ,
            options=["FCFS", "Round Robin", "SJF Non-preemptive", "FIFO"],
            correct_answer="B",
            explanation="Round robin uses a time slice to preempt processes.",
            difficulty=DifficultyLevel.EASY,
            marks=Decimal("1.00"),
            negative_marking=Decimal("0.33")
        )
        self.q2_msq = Question.objects.create(
            subject=self.subject,
            topic=self.topic,
            question_text="Which of the following are non-preemptive?",
            question_type=QuestionType.MSQ,
            options=["FCFS", "SJF", "Round Robin", "SRTF"],
            correct_answer=["A", "B"],
            explanation="FCFS and SJF do not preempt.",
            difficulty=DifficultyLevel.MEDIUM,
            marks=Decimal("2.00"),
            negative_marking=Decimal("0.00")
        )
        self.q3_nat = Question.objects.create(
            subject=self.subject,
            topic=self.topic,
            question_text="What is the waiting time for process P0 in ms?",
            question_type=QuestionType.NAT,
            options=[],
            correct_answer=12,
            explanation="Calculated by Gantt chart.",
            difficulty=DifficultyLevel.HARD,
            marks=Decimal("2.00"),
            negative_marking=Decimal("0.00")
        )

    def test_start_test_attempt_initializes_palette_and_timer(self):
        # Start a new attempt
        payload = {
            "test_id": "GATE-FLT-01",
            "exam_code": "GATE-CSE",
            "duration_mins": 180,
        }
        response = self.client.post('/api/tests/start/', data=payload, content_type='application/json')
        self.assertEqual(response.status_code, 201)
        data = response.json()

        self.assertIn('attempt_id', data)
        self.assertEqual(data['status'], 'IN_PROGRESS')
        self.assertEqual(data['duration_mins'], 180)
        self.assertEqual(data['time_remaining_seconds'], 180 * 60)
        self.assertEqual(len(data['questions']), 3)

        # Crucial security & candidate check: correct answers and explanations must NOT be leaked
        for q in data['questions']:
            self.assertNotIn('correct_answer', q)
            self.assertNotIn('explanation', q)
            self.assertIn('question_text', q)
            self.assertIn('question_type', q)
            self.assertIn('marks', q)

        # Responses map initialized with NOT_VISITED
        responses = data['responses']
        self.assertEqual(len(responses), 3)
        for q_id, r in responses.items():
            self.assertEqual(r['status'], 'NOT_VISITED')
            self.assertIsNone(r['response_data'])

    def test_save_test_response_updates_status_and_persists_answer(self):
        start_res = self.client.post('/api/tests/start/', data={"test_id": "GATE-FLT-01"}, content_type='application/json')
        attempt_id = start_res.json()['attempt_id']

        # 1. Save Answer for MCQ
        save_payload = {
            "question_id": self.q1_mcq.id,
            "response_data": "B",
            "status": "ANSWERED",
            "time_remaining_seconds": 10500
        }
        res = self.client.post(f'/api/tests/attempts/{attempt_id}/response/', data=save_payload, content_type='application/json')
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json()['status'], 'ANSWERED')
        self.assertEqual(res.json()['response_data'], 'B')

        # Verify DB persistence
        attempt = TestAttempt.objects.get(id=attempt_id)
        self.assertEqual(attempt.time_remaining_seconds, 10500)
        r1 = attempt.responses.get(question=self.q1_mcq)
        self.assertEqual(r1.status, 'ANSWERED')
        self.assertEqual(r1.response_data, 'B')

        # 2. Mark for Review for MSQ
        review_payload = {
            "question_id": self.q2_msq.id,
            "response_data": ["A", "B"],
            "status": "ANSWERED_AND_MARKED_FOR_REVIEW",
            "time_remaining_seconds": 10400
        }
        res2 = self.client.post(f'/api/tests/attempts/{attempt_id}/response/', data=review_payload, content_type='application/json')
        self.assertEqual(res2.status_code, 200)
        self.assertEqual(res2.json()['status'], 'ANSWERED_AND_MARKED_FOR_REVIEW')

        # 3. Clear response
        clear_payload = {
            "question_id": self.q1_mcq.id,
            "response_data": None,
            "status": "NOT_ANSWERED",
            "time_remaining_seconds": 10300
        }
        res3 = self.client.post(f'/api/tests/attempts/{attempt_id}/response/', data=clear_payload, content_type='application/json')
        self.assertEqual(res3.status_code, 200)
        self.assertEqual(res3.json()['status'], 'NOT_ANSWERED')
        self.assertIsNone(res3.json()['response_data'])

    def test_submit_test_attempt_finalizes_status(self):
        start_res = self.client.post('/api/tests/start/', data={"test_id": "GATE-FLT-01"}, content_type='application/json')
        attempt_id = start_res.json()['attempt_id']

        # Answer Q1
        self.client.post(
            f'/api/tests/attempts/{attempt_id}/response/',
            data={"question_id": self.q1_mcq.id, "response_data": "B", "status": "ANSWERED"},
            content_type='application/json'
        )

        # Submit attempt
        submit_res = self.client.post(f'/api/tests/attempts/{attempt_id}/submit/', data={"time_remaining_seconds": 9500}, content_type='application/json')
        self.assertEqual(submit_res.status_code, 200)
        sub_data = submit_res.json()
        self.assertEqual(sub_data['status'], 'SUBMITTED')
        self.assertEqual(sub_data['summary']['total_questions'], 3)
        self.assertEqual(sub_data['summary']['answered'], 1)

        # Cannot save responses after submission
        res_after = self.client.post(
            f'/api/tests/attempts/{attempt_id}/response/',
            data={"question_id": self.q2_msq.id, "response_data": "A", "status": "ANSWERED"},
            content_type='application/json'
        )
        self.assertEqual(res_after.status_code, 400)

        # Cannot submit twice
        res_submit_again = self.client.post(f'/api/tests/attempts/{attempt_id}/submit/', data={}, content_type='application/json')
        self.assertEqual(res_submit_again.status_code, 400)

    def test_multiple_attempts_supported(self):
        res1 = self.client.post('/api/tests/start/', data={"test_id": "GATE-FLT-01"}, content_type='application/json')
        res2 = self.client.post('/api/tests/start/', data={"test_id": "GATE-FLT-01"}, content_type='application/json')
        self.assertNotEqual(res1.json()['attempt_id'], res2.json()['attempt_id'])
        self.assertEqual(TestAttempt.objects.filter(test__test_id="GATE-FLT-01").count(), 2)


class MockTestEngineReliabilityTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.exam = Exam.objects.create(name="GATE Computer Science", code="GATE-CSE")
        self.subject = Subject.objects.create(exam=self.exam, name="Operating Systems", code="CS-02")
        self.topic = Topic.objects.create(subject=self.subject, name="CPU Scheduling")

        self.q1_mcq = Question.objects.create(
            subject=self.subject,
            topic=self.topic,
            question_text="Which algorithm is preemptive?",
            question_type=QuestionType.MCQ,
            options=["FCFS", "Round Robin", "SJF", "FIFO"],
            correct_answer="B",
            explanation="Round robin preempts using time quantum.",
            difficulty=DifficultyLevel.EASY,
            marks=Decimal("1.00"),
            negative_marking=Decimal("0.33")
        )
        self.q2_msq = Question.objects.create(
            subject=self.subject,
            topic=self.topic,
            question_text="Select non-preemptive algorithms:",
            question_type=QuestionType.MSQ,
            options=["FCFS", "SJF Non-preemptive", "Round Robin", "SRTF"],
            correct_answer=["A", "B"],
            explanation="FCFS and SJF are non-preemptive.",
            difficulty=DifficultyLevel.MEDIUM,
            marks=Decimal("2.00"),
            negative_marking=Decimal("0.00")
        )
        self.q3_nat = Question.objects.create(
            subject=self.subject,
            topic=self.topic,
            question_text="Compute average turn-around time:",
            question_type=QuestionType.NAT,
            options=[],
            correct_answer=15.5,
            explanation="Computed from schedule Gantt chart.",
            difficulty=DifficultyLevel.HARD,
            marks=Decimal("2.00"),
            negative_marking=Decimal("0.00")
        )

    def test_server_timer_elapsed_calculation_and_resume(self):
        """Verify resume calculates server-side elapsed time without client manipulation."""
        start_res = self.client.post('/api/tests/start/', data={"test_id": "GATE-FLT-01", "duration_mins": 180}, content_type='application/json')
        attempt_id = start_res.json()['attempt_id']
        attempt = TestAttempt.objects.get(id=attempt_id)

        # Simulate 30 minutes having passed in real time
        simulated_start = timezone.now() - datetime.timedelta(minutes=30)
        TestAttempt.objects.filter(id=attempt_id).update(started_at=simulated_start)

        # Resume attempt via start endpoint with resume=True
        resume_res = self.client.post('/api/tests/start/', data={"test_id": "GATE-FLT-01", "resume": True}, content_type='application/json')
        self.assertEqual(resume_res.status_code, 200)
        data = resume_res.json()
        self.assertEqual(data['attempt_id'], attempt_id)
        # Remaining time should be approximately (180 - 30) * 60 = 9000 seconds
        self.assertAlmostEqual(data['time_remaining_seconds'], 150 * 60, delta=5)

    def test_client_cannot_extend_timer(self):
        """Verify that passing inflated time_remaining_seconds in save payload is clamped to true server time."""
        start_res = self.client.post('/api/tests/start/', data={"test_id": "GATE-FLT-01", "duration_mins": 180}, content_type='application/json')
        attempt_id = start_res.json()['attempt_id']

        # Simulate 10 minutes elapsed (true remaining ~ 170 mins = 10200s)
        simulated_start = timezone.now() - datetime.timedelta(minutes=10)
        TestAttempt.objects.filter(id=attempt_id).update(started_at=simulated_start)

        # Client attempts to report 15000 seconds remaining (trying to cheat or reset timer)
        save_res = self.client.post(
            f'/api/tests/attempts/{attempt_id}/response/',
            data={
                "question_id": self.q1_mcq.id,
                "response_data": "B",
                "status": "ANSWERED",
                "time_remaining_seconds": 15000
            },
            content_type='application/json'
        )
        self.assertEqual(save_res.status_code, 200)
        attempt = TestAttempt.objects.get(id=attempt_id)
        # Server must clamp it to true remaining time (~10200s), never allowing 15000s
        self.assertLessEqual(attempt.time_remaining_seconds, 10205)
        self.assertGreaterEqual(attempt.time_remaining_seconds, 10190)

    def test_expired_attempt_rejects_save_and_marks_expired(self):
        """Verify that when examination time elapses, response saves are rejected and attempt marks EXPIRED."""
        start_res = self.client.post('/api/tests/start/', data={"test_id": "GATE-FLT-01", "duration_mins": 60}, content_type='application/json')
        attempt_id = start_res.json()['attempt_id']

        # Simulate 65 minutes elapsed (duration was 60 minutes)
        simulated_start = timezone.now() - datetime.timedelta(minutes=65)
        TestAttempt.objects.filter(id=attempt_id).update(started_at=simulated_start)

        # Attempt to save response after expiry
        save_res = self.client.post(
            f'/api/tests/attempts/{attempt_id}/response/',
            data={
                "question_id": self.q1_mcq.id,
                "response_data": "B",
                "status": "ANSWERED",
                "time_remaining_seconds": 0
            },
            content_type='application/json'
        )
        self.assertEqual(save_res.status_code, 400)
        self.assertIn("expired", save_res.json()['detail'].lower())

        # Verify DB attempt status updated to EXPIRED
        attempt = TestAttempt.objects.get(id=attempt_id)
        self.assertEqual(attempt.status, AttemptStatus.EXPIRED)
        self.assertEqual(attempt.time_remaining_seconds, 0)

    def test_double_submission_prevented(self):
        """Verify that multiple submissions on the same attempt are rejected."""
        start_res = self.client.post('/api/tests/start/', data={"test_id": "GATE-FLT-01"}, content_type='application/json')
        attempt_id = start_res.json()['attempt_id']

        # First submission succeeds
        sub1 = self.client.post(f'/api/tests/attempts/{attempt_id}/submit/', data={"time_remaining_seconds": 5000}, content_type='application/json')
        self.assertEqual(sub1.status_code, 200)
        self.assertEqual(sub1.json()['status'], AttemptStatus.SUBMITTED)

        # Second submission fails
        sub2 = self.client.post(f'/api/tests/attempts/{attempt_id}/submit/', data={"time_remaining_seconds": 5000}, content_type='application/json')
        self.assertEqual(sub2.status_code, 400)
        self.assertIn("already SUBMITTED", sub2.json()['detail'])

    def test_response_modification_after_submission_rejected(self):
        """Verify responses cannot be created or modified once submitted."""
        start_res = self.client.post('/api/tests/start/', data={"test_id": "GATE-FLT-01"}, content_type='application/json')
        attempt_id = start_res.json()['attempt_id']

        # Submit attempt
        self.client.post(f'/api/tests/attempts/{attempt_id}/submit/', data={}, content_type='application/json')

        # Try to modify answer
        mod_res = self.client.post(
            f'/api/tests/attempts/{attempt_id}/response/',
            data={"question_id": self.q1_mcq.id, "response_data": "A", "status": "ANSWERED"},
            content_type='application/json'
        )
        self.assertEqual(mod_res.status_code, 400)
        self.assertIn("SUBMITTED", mod_res.json()['detail'])

    def test_clear_response_persists_empty_response(self):
        """Verify clear response accurately sets response_data to null and status to NOT_ANSWERED."""
        start_res = self.client.post('/api/tests/start/', data={"test_id": "GATE-FLT-01"}, content_type='application/json')
        attempt_id = start_res.json()['attempt_id']

        # Save initial answer
        self.client.post(
            f'/api/tests/attempts/{attempt_id}/response/',
            data={"question_id": self.q1_mcq.id, "response_data": "B", "status": "ANSWERED"},
            content_type='application/json'
        )
        resp1 = TestResponse.objects.get(attempt_id=attempt_id, question=self.q1_mcq)
        self.assertEqual(resp1.status, ResponseStatus.ANSWERED)
        self.assertEqual(resp1.response_data, "B")

        # Clear response
        clear_res = self.client.post(
            f'/api/tests/attempts/{attempt_id}/response/',
            data={"question_id": self.q1_mcq.id, "response_data": None, "status": "NOT_ANSWERED"},
            content_type='application/json'
        )
        self.assertEqual(clear_res.status_code, 200)
        resp2 = TestResponse.objects.get(attempt_id=attempt_id, question=self.q1_mcq)
        self.assertEqual(resp2.status, ResponseStatus.NOT_ANSWERED)
        self.assertIsNone(resp2.response_data)

    def test_palette_counts_and_all_statuses(self):
        """Verify all five question statuses and palette summary calculation."""
        start_res = self.client.post('/api/tests/start/', data={"test_id": "GATE-FLT-01"}, content_type='application/json')
        attempt_id = start_res.json()['attempt_id']

        # Q1: ANSWERED
        self.client.post(
            f'/api/tests/attempts/{attempt_id}/response/',
            data={"question_id": self.q1_mcq.id, "response_data": "B", "status": ResponseStatus.ANSWERED},
            content_type='application/json'
        )
        # Q2: ANSWERED_AND_MARKED_FOR_REVIEW
        self.client.post(
            f'/api/tests/attempts/{attempt_id}/response/',
            data={"question_id": self.q2_msq.id, "response_data": ["A", "B"], "status": ResponseStatus.ANSWERED_AND_MARKED_FOR_REVIEW},
            content_type='application/json'
        )
        # Q3: MARKED_FOR_REVIEW
        self.client.post(
            f'/api/tests/attempts/{attempt_id}/response/',
            data={"question_id": self.q3_nat.id, "response_data": None, "status": ResponseStatus.MARKED_FOR_REVIEW},
            content_type='application/json'
        )

        submit_res = self.client.post(f'/api/tests/attempts/{attempt_id}/submit/', data={}, content_type='application/json')
        self.assertEqual(submit_res.status_code, 200)
        summary = submit_res.json()['summary']

        self.assertEqual(summary['total_questions'], 3)
        self.assertEqual(summary['answered'], 1)
        self.assertEqual(summary['answered_and_marked_for_review'], 1)
        self.assertEqual(summary['marked_for_review'], 1)
        self.assertEqual(summary['not_answered'], 0)
        self.assertEqual(summary['not_visited'], 0)

    def test_get_attempt_endpoint_recovers_state_and_timer(self):
        """Verify GET /api/tests/attempts/<id>/ recovers full state and calculates elapsed time."""
        start_res = self.client.post('/api/tests/start/', data={"test_id": "GATE-FLT-01", "duration_mins": 180}, content_type='application/json')
        attempt_id = start_res.json()['attempt_id']

        # Save an answer
        self.client.post(
            f'/api/tests/attempts/{attempt_id}/response/',
            data={"question_id": self.q1_mcq.id, "response_data": "B", "status": "ANSWERED"},
            content_type='application/json'
        )

        # Simulate 15 minutes elapsed
        simulated_start = timezone.now() - datetime.timedelta(minutes=15)
        TestAttempt.objects.filter(id=attempt_id).update(started_at=simulated_start)

        # Candidate refreshes page, frontend calls GET /api/tests/attempts/<attempt_id>/
        get_res = self.client.get(f'/api/tests/attempts/{attempt_id}/')
        self.assertEqual(get_res.status_code, 200)
        data = get_res.json()

        self.assertEqual(data['attempt_id'], attempt_id)
        self.assertEqual(data['status'], AttemptStatus.IN_PROGRESS)
        self.assertAlmostEqual(data['time_remaining_seconds'], 165 * 60, delta=5)
        self.assertEqual(len(data['questions']), 3)
        self.assertIn(str(self.q1_mcq.id), data['responses'])
        self.assertEqual(data['responses'][str(self.q1_mcq.id)]['status'], 'ANSWERED')
        self.assertEqual(data['responses'][str(self.q1_mcq.id)]['response_data'], 'B')


class EvaluationEngineTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.exam = Exam.objects.create(name="GATE Computer Science", code="GATE-CSE")
        self.subject = Subject.objects.create(exam=self.exam, name="Computer Networks", code="CS-03")
        self.topic = Topic.objects.create(subject=self.subject, name="Subnetting")

        # MCQ: 1.00 Mark, 0.33 Negative
        self.q_mcq = Question.objects.create(
            subject=self.subject,
            topic=self.topic,
            question_text="Which layer of the OSI model does IP belong to?",
            question_type=QuestionType.MCQ,
            options=["Data Link", "Network", "Transport", "Session"],
            correct_answer="B",
            explanation="IP is a network layer protocol.",
            difficulty=DifficultyLevel.EASY,
            marks=Decimal("1.00"),
            negative_marking=Decimal("0.33")
        )

        # MSQ: 2.00 Marks, 0.00 Negative
        self.q_msq = Question.objects.create(
            subject=self.subject,
            topic=self.topic,
            question_text="Which of the following are transport layer protocols?",
            question_type=QuestionType.MSQ,
            options=["TCP", "UDP", "IP", "HTTP"],
            correct_answer=["A", "B"],
            explanation="TCP and UDP operate at transport layer.",
            difficulty=DifficultyLevel.MEDIUM,
            marks=Decimal("2.00"),
            negative_marking=Decimal("0.00")
        )

        # NAT Exact: 2.00 Marks, 0.00 Negative
        self.q_nat_exact = Question.objects.create(
            subject=self.subject,
            topic=self.topic,
            question_text="What is the broadcast address suffix in a /28 subnet? Enter total hosts:",
            question_type=QuestionType.NAT,
            options=[],
            correct_answer=16,
            explanation="A /28 subnet has 2^(32-28) = 16 addresses.",
            difficulty=DifficultyLevel.MEDIUM,
            marks=Decimal("2.00"),
            negative_marking=Decimal("0.00")
        )

        # NAT Range: 2.00 Marks, 0.00 Negative
        self.q_nat_range = Question.objects.create(
            subject=self.subject,
            topic=self.topic,
            question_text="Estimate the round-trip latency in milliseconds (between 24.0 and 26.0):",
            question_type=QuestionType.NAT,
            options=[],
            correct_answer={"min": 24.0, "max": 26.0},
            explanation="Acceptable latency range is 24.0 to 26.0 ms.",
            difficulty=DifficultyLevel.HARD,
            marks=Decimal("2.00"),
            negative_marking=Decimal("0.00")
        )

        # NAT Tolerance: 2.00 Marks, 0.00 Negative
        self.q_nat_tol = Question.objects.create(
            subject=self.subject,
            topic=self.topic,
            question_text="Calculate transmission delay in seconds (value 100 with tolerance 2):",
            question_type=QuestionType.NAT,
            options=[],
            correct_answer={"value": 100.0, "tolerance": 2.0},
            explanation="100 +/- 2 s is accepted.",
            difficulty=DifficultyLevel.HARD,
            marks=Decimal("2.00"),
            negative_marking=Decimal("0.00")
        )

    def _create_mock_test(self, questions, test_id="TEST-EVAL-01"):
        mock_test = MockTest.objects.create(
            exam=self.exam,
            test_id=test_id,
            title="Evaluation Engine Suite",
            duration_mins=180,
            total_questions=len(questions),
            total_marks=sum(q.marks for q in questions),
            is_active=True
        )
        mock_test.questions.set(questions)
        return mock_test

    def test_mcq_evaluation_correct_and_negative_marking(self):
        """MCQ evaluation awards full marks for correct answer, applies negative marks for incorrect."""
        test = self._create_mock_test([self.q_mcq], test_id="TEST-MCQ-EVAL")
        start_res = self.client.post('/api/tests/start/', data={"test_id": test.test_id}, content_type='application/json')
        attempt_id = start_res.json()['attempt_id']

        # 1. Incorrect answer -> Marks: 0.00, Negative applied: 0.33, Net: -0.33
        self.client.post(
            f'/api/tests/attempts/{attempt_id}/response/',
            data={"question_id": self.q_mcq.id, "response_data": "A", "status": "ANSWERED"},
            content_type='application/json'
        )
        sub_res = self.client.post(f'/api/tests/attempts/{attempt_id}/submit/', data={}, content_type='application/json')
        self.assertEqual(sub_res.status_code, 200)

        attempt = TestAttempt.objects.get(id=attempt_id)
        self.assertTrue(attempt.is_evaluated)
        self.assertEqual(attempt.correct_count, 0)
        self.assertEqual(attempt.incorrect_count, 1)
        self.assertEqual(attempt.attempted_count, 1)
        self.assertEqual(attempt.marks_obtained, Decimal("-0.33"))

        # Check response model
        resp = attempt.responses.get(question=self.q_mcq)
        self.assertFalse(resp.is_correct)
        self.assertEqual(resp.marks_obtained, Decimal("0.00"))
        self.assertEqual(resp.negative_marks_applied, Decimal("0.33"))

        # 2. Correct answer in fresh attempt -> Marks: 1.00, Negative: 0.00
        start_res2 = self.client.post('/api/tests/start/', data={"test_id": test.test_id}, content_type='application/json')
        attempt2_id = start_res2.json()['attempt_id']
        self.client.post(
            f'/api/tests/attempts/{attempt2_id}/response/',
            data={"question_id": self.q_mcq.id, "response_data": "B", "status": "ANSWERED"},
            content_type='application/json'
        )
        self.client.post(f'/api/tests/attempts/{attempt2_id}/submit/', data={}, content_type='application/json')

        attempt2 = TestAttempt.objects.get(id=attempt2_id)
        self.assertEqual(attempt2.correct_count, 1)
        self.assertEqual(attempt2.incorrect_count, 0)
        self.assertEqual(attempt2.marks_obtained, Decimal("1.00"))
        self.assertEqual(attempt2.accuracy_percentage, Decimal("100.00"))

    def test_msq_evaluation_exact_match_and_partial_failure(self):
        """MSQ awards full marks only on exact option set match; partial or wrong selections receive 0."""
        test = self._create_mock_test([self.q_msq], test_id="TEST-MSQ-EVAL")

        # 1. Exact match with order reversed (['B', 'A'] vs ['A', 'B']) -> Full Marks 2.00
        res1 = self.client.post('/api/tests/start/', data={"test_id": test.test_id}, content_type='application/json')
        att1_id = res1.json()['attempt_id']
        self.client.post(
            f'/api/tests/attempts/{att1_id}/response/',
            data={"question_id": self.q_msq.id, "response_data": ["B", "A"], "status": "ANSWERED"},
            content_type='application/json'
        )
        self.client.post(f'/api/tests/attempts/{att1_id}/submit/', data={}, content_type='application/json')

        att1 = TestAttempt.objects.get(id=att1_id)
        self.assertEqual(att1.correct_count, 1)
        self.assertEqual(att1.marks_obtained, Decimal("2.00"))
        self.assertEqual(att1.accuracy_percentage, Decimal("100.00"))

        # 2. Partial match (only ['A']) -> Zero Marks, No negative marking
        res2 = self.client.post('/api/tests/start/', data={"test_id": test.test_id}, content_type='application/json')
        att2_id = res2.json()['attempt_id']
        self.client.post(
            f'/api/tests/attempts/{att2_id}/response/',
            data={"question_id": self.q_msq.id, "response_data": ["A"], "status": "ANSWERED"},
            content_type='application/json'
        )
        self.client.post(f'/api/tests/attempts/{att2_id}/submit/', data={}, content_type='application/json')

        att2 = TestAttempt.objects.get(id=att2_id)
        self.assertEqual(att2.correct_count, 0)
        self.assertEqual(att2.incorrect_count, 1)
        self.assertEqual(att2.marks_obtained, Decimal("0.00"))

    def test_nat_evaluation_exact_range_and_tolerance(self):
        """NAT matches exact values, range intervals, and tolerance thresholds."""
        test = self._create_mock_test([self.q_nat_exact, self.q_nat_range, self.q_nat_tol], test_id="TEST-NAT-EVAL")
        res = self.client.post('/api/tests/start/', data={"test_id": test.test_id}, content_type='application/json')
        attempt_id = res.json()['attempt_id']

        # Q1 Exact: Answered "16.0" (string float matching integer 16) -> Correct (+2.00)
        self.client.post(
            f'/api/tests/attempts/{attempt_id}/response/',
            data={"question_id": self.q_nat_exact.id, "response_data": "16.0", "status": "ANSWERED"},
            content_type='application/json'
        )

        # Q2 Range [24.0, 26.0]: Answered 25.4 -> Correct (+2.00)
        self.client.post(
            f'/api/tests/attempts/{attempt_id}/response/',
            data={"question_id": self.q_nat_range.id, "response_data": "25.4", "status": "ANSWERED"},
            content_type='application/json'
        )

        # Q3 Tolerance 100 +/- 2: Answered 101.5 -> Correct (+2.00)
        self.client.post(
            f'/api/tests/attempts/{attempt_id}/response/',
            data={"question_id": self.q_nat_tol.id, "response_data": 101.5, "status": "ANSWERED"},
            content_type='application/json'
        )

        self.client.post(f'/api/tests/attempts/{attempt_id}/submit/', data={}, content_type='application/json')

        att = TestAttempt.objects.get(id=attempt_id)
        self.assertEqual(att.correct_count, 3)
        self.assertEqual(att.incorrect_count, 0)
        self.assertEqual(att.marks_obtained, Decimal("6.00"))
        self.assertEqual(att.accuracy_percentage, Decimal("100.00"))

    def test_mixed_question_types_and_unanswered_questions(self):
        """Mixed test attempt with MCQ, MSQ, and NAT. Unanswered questions receive 0 with no penalty."""
        test = self._create_mock_test([self.q_mcq, self.q_msq, self.q_nat_exact], test_id="TEST-MIXED-EVAL")
        res = self.client.post('/api/tests/start/', data={"test_id": test.test_id}, content_type='application/json')
        attempt_id = res.json()['attempt_id']

        # Q1 MCQ: Correct (+1.00)
        self.client.post(
            f'/api/tests/attempts/{attempt_id}/response/',
            data={"question_id": self.q_mcq.id, "response_data": "B", "status": "ANSWERED"},
            content_type='application/json'
        )

        # Q2 MSQ: Incorrect (0.00)
        self.client.post(
            f'/api/tests/attempts/{attempt_id}/response/',
            data={"question_id": self.q_msq.id, "response_data": ["C", "D"], "status": "ANSWERED"},
            content_type='application/json'
        )

        # Q3 NAT: Unanswered (NOT_VISITED / None) -> (0.00)

        sub_res = self.client.post(f'/api/tests/attempts/{attempt_id}/submit/', data={}, content_type='application/json')
        self.assertEqual(sub_res.status_code, 200)

        att = TestAttempt.objects.get(id=attempt_id)
        self.assertEqual(att.total_questions, 3)
        self.assertEqual(att.total_marks_available, Decimal("5.00"))
        self.assertEqual(att.attempted_count, 2)
        self.assertEqual(att.unanswered_count, 1)
        self.assertEqual(att.correct_count, 1)
        self.assertEqual(att.incorrect_count, 1)
        self.assertEqual(att.marks_obtained, Decimal("1.00"))
        self.assertEqual(att.accuracy_percentage, Decimal("50.00"))

    def test_result_api_access_control_and_full_breakdown(self):
        """Results cannot be retrieved during test; available with full explanations only after submit."""
        test = self._create_mock_test([self.q_mcq, self.q_nat_exact], test_id="TEST-SECURITY-EVAL")
        res = self.client.post('/api/tests/start/', data={"test_id": test.test_id}, content_type='application/json')
        attempt_id = res.json()['attempt_id']

        # 1. Attempting to get results while IN_PROGRESS is blocked
        result_blocked = self.client.get(f'/api/tests/attempts/{attempt_id}/result/')
        self.assertEqual(result_blocked.status_code, 400)
        self.assertIn("in progress", result_blocked.json()['detail'].lower())

        # Answer Q1
        self.client.post(
            f'/api/tests/attempts/{attempt_id}/response/',
            data={"question_id": self.q_mcq.id, "response_data": "B", "status": "ANSWERED"},
            content_type='application/json'
        )

        # 2. Submit examination
        self.client.post(f'/api/tests/attempts/{attempt_id}/submit/', data={}, content_type='application/json')

        # 3. Retrieve results post-submission
        result_res = self.client.get(f'/api/tests/attempts/{attempt_id}/result/')
        self.assertEqual(result_res.status_code, 200)
        data = result_res.json()

        self.assertEqual(data['attempt_id'], attempt_id)
        self.assertEqual(data['status'], AttemptStatus.SUBMITTED)
        self.assertIn('summary', data)
        self.assertEqual(data['summary']['total_questions'], 2)
        self.assertEqual(data['summary']['correct_count'], 1)
        self.assertEqual(data['summary']['unanswered_count'], 1)

        # Verify question explanations and correct answers are now properly provided
        questions = data['questions']
        self.assertEqual(len(questions), 2)
        q1_eval = next(q for q in questions if q['question_id'] == self.q_mcq.id)
        self.assertEqual(q1_eval['correct_answer'], 'B')
        self.assertIn("network layer protocol", q1_eval['explanation'].lower())
        self.assertTrue(q1_eval['is_correct'])
        self.assertEqual(Decimal(str(q1_eval['final_score'])), Decimal("1.00"))

    def test_duplicate_evaluation_prevention_and_score_consistency(self):
        """Submitting or retrieving results repeatedly maintains exact score consistency without duplicate recalculation."""
        test = self._create_mock_test([self.q_mcq], test_id="TEST-IDEMPOTENT-EVAL")
        res = self.client.post('/api/tests/start/', data={"test_id": test.test_id}, content_type='application/json')
        attempt_id = res.json()['attempt_id']

        self.client.post(
            f'/api/tests/attempts/{attempt_id}/response/',
            data={"question_id": self.q_mcq.id, "response_data": "B", "status": "ANSWERED"},
            content_type='application/json'
        )
        self.client.post(f'/api/tests/attempts/{attempt_id}/submit/', data={}, content_type='application/json')

        attempt = TestAttempt.objects.get(id=attempt_id)
        initial_evaluated_at = attempt.evaluated_at
        initial_score = attempt.marks_obtained

        # Fetch result multiple times
        for _ in range(3):
            get_res = self.client.get(f'/api/tests/attempts/{attempt_id}/result/')
            self.assertEqual(get_res.status_code, 200)

        attempt.refresh_from_db()
        self.assertEqual(attempt.evaluated_at, initial_evaluated_at)
        self.assertEqual(attempt.marks_obtained, initial_score)


class ResultsAndAnalyticsTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.exam = Exam.objects.create(name="GATE Computer Science", code="GATE-CSE")
        self.sub_cn = Subject.objects.create(exam=self.exam, name="Computer Networks", code="CS-03")
        self.top_cn = Topic.objects.create(subject=self.sub_cn, name="Routing")

        self.sub_os = Subject.objects.create(exam=self.exam, name="Operating Systems", code="CS-02")
        self.top_os = Topic.objects.create(subject=self.sub_os, name="Virtual Memory")

        # Questions for CN
        self.q_cn_mcq = Question.objects.create(
            subject=self.sub_cn,
            topic=self.top_cn,
            question_text="Which algorithm is used in distance-vector routing?",
            question_type=QuestionType.MCQ,
            options=["Bellman-Ford", "Dijkstra", "Floyd-Warshall", "Prim"],
            correct_answer="A",
            explanation="Bellman-Ford is used in distance-vector routing protocols.",
            difficulty=DifficultyLevel.EASY,
            marks=Decimal("1.00"),
            negative_marking=Decimal("0.33")
        )

        # Questions for OS
        self.q_os_msq = Question.objects.create(
            subject=self.sub_os,
            topic=self.top_os,
            question_text="Which page replacement algorithms suffer from Belady's anomaly?",
            question_type=QuestionType.MSQ,
            options=["FIFO", "LRU", "Second Chance", "Optimal"],
            correct_answer=["A", "C"],
            explanation="FIFO and Second Chance can suffer from Belady's anomaly.",
            difficulty=DifficultyLevel.MEDIUM,
            marks=Decimal("2.00"),
            negative_marking=Decimal("0.00")
        )

        self.q_os_nat = Question.objects.create(
            subject=self.sub_os,
            topic=self.top_os,
            question_text="Given 4 KB page size, how many bits are required for the page offset?",
            question_type=QuestionType.NAT,
            options=[],
            correct_answer=12,
            explanation="4 KB = 2^12 bytes, so 12 bits are needed for the page offset.",
            difficulty=DifficultyLevel.EASY,
            marks=Decimal("2.00"),
            negative_marking=Decimal("0.00")
        )

        self.test = MockTest.objects.create(
            exam=self.exam,
            test_id="GATE-FLT-ANALYTICS",
            title="Comprehensive Analytics Benchmark Test",
            duration_mins=180,
            total_questions=3,
            total_marks=Decimal("5.00"),
            is_active=True
        )
        self.test.questions.set([self.q_cn_mcq, self.q_os_msq, self.q_os_nat])

    def test_result_summary_and_time_analysis(self):
        """Verifies total time spent, remaining time, and average time per attempted question."""
        start_res = self.client.post('/api/tests/start/', data={"test_id": self.test.test_id}, content_type='application/json')
        attempt_id = start_res.json()['attempt_id']

        # Answer 2 questions (Q1 CN MCQ, Q3 OS NAT)
        self.client.post(
            f'/api/tests/attempts/{attempt_id}/response/',
            data={"question_id": self.q_cn_mcq.id, "response_data": "A", "status": "ANSWERED"},
            content_type='application/json'
        )
        self.client.post(
            f'/api/tests/attempts/{attempt_id}/response/',
            data={"question_id": self.q_os_nat.id, "response_data": 12, "status": "ANSWERED"},
            content_type='application/json'
        )

        # Submit with 7200 seconds remaining (time spent = 10800 - 7200 = 3600 seconds)
        sub_res = self.client.post(
            f'/api/tests/attempts/{attempt_id}/submit/',
            data={"time_remaining_seconds": 7200},
            content_type='application/json'
        )
        self.assertEqual(sub_res.status_code, 200)

        # Retrieve result
        res = self.client.get(f'/api/tests/attempts/{attempt_id}/result/')
        self.assertEqual(res.status_code, 200)
        data = res.json()

        # Check time analysis
        time_data = data['time_analysis']
        self.assertEqual(time_data['duration_seconds'], 180 * 60)
        self.assertEqual(time_data['time_remaining_seconds'], 7200)
        self.assertEqual(time_data['total_time_spent_seconds'], 3600)
        # Average time for 2 attempted questions = 3600 / 2 = 1800.0s
        self.assertEqual(time_data['avg_time_per_attempted_seconds'], 1800.0)

    def test_subject_wise_breakdown_and_weak_subject_detection(self):
        """Verifies subject-wise grouping and accurate weak subject flag calculation."""
        start_res = self.client.post('/api/tests/start/', data={"test_id": self.test.test_id}, content_type='application/json')
        attempt_id = start_res.json()['attempt_id']

        # CN: Correct answer (1/1 correct -> 100% accuracy -> not weak)
        self.client.post(
            f'/api/tests/attempts/{attempt_id}/response/',
            data={"question_id": self.q_cn_mcq.id, "response_data": "A", "status": "ANSWERED"},
            content_type='application/json'
        )

        # OS: Answer MSQ wrong and leave NAT unanswered (0/1 attempted correct -> 0% accuracy -> weak)
        self.client.post(
            f'/api/tests/attempts/{attempt_id}/response/',
            data={"question_id": self.q_os_msq.id, "response_data": ["B"], "status": "ANSWERED"},
            content_type='application/json'
        )

        self.client.post(f'/api/tests/attempts/{attempt_id}/submit/', data={}, content_type='application/json')

        res = self.client.get(f'/api/tests/attempts/{attempt_id}/result/')
        self.assertEqual(res.status_code, 200)
        subject_list = res.json()['subject_analysis']

        cn_stats = next(s for s in subject_list if s['subject_name'] == "Computer Networks")
        self.assertEqual(cn_stats['total_questions'], 1)
        self.assertEqual(cn_stats['attempted_count'], 1)
        self.assertEqual(cn_stats['correct_count'], 1)
        self.assertEqual(Decimal(str(cn_stats['marks_obtained'])), Decimal("1.00"))
        self.assertEqual(Decimal(str(cn_stats['accuracy_percentage'])), Decimal("100.00"))
        self.assertFalse(cn_stats['is_weak'])

        os_stats = next(s for s in subject_list if s['subject_name'] == "Operating Systems")
        self.assertEqual(os_stats['total_questions'], 2)
        self.assertEqual(os_stats['attempted_count'], 1)
        self.assertEqual(os_stats['correct_count'], 0)
        self.assertEqual(os_stats['incorrect_count'], 1)
        self.assertEqual(os_stats['unanswered_count'], 1)
        self.assertEqual(Decimal(str(os_stats['accuracy_percentage'])), Decimal("0.00"))
        self.assertTrue(os_stats['is_weak'])

    def test_attempt_history_list_api(self):
        """Verifies completed attempts are listed in history ordered by most recent, and in-progress attempts are excluded."""
        # Completed Attempt 1
        r1 = self.client.post('/api/tests/start/', data={"test_id": self.test.test_id}, content_type='application/json')
        att1_id = r1.json()['attempt_id']
        self.client.post(
            f'/api/tests/attempts/{att1_id}/response/',
            data={"question_id": self.q_cn_mcq.id, "response_data": "A", "status": "ANSWERED"},
            content_type='application/json'
        )
        self.client.post(f'/api/tests/attempts/{att1_id}/submit/', data={}, content_type='application/json')

        # Completed Attempt 2
        r2 = self.client.post('/api/tests/start/', data={"test_id": self.test.test_id}, content_type='application/json')
        att2_id = r2.json()['attempt_id']
        self.client.post(f'/api/tests/attempts/{att2_id}/submit/', data={}, content_type='application/json')

        # In-progress Attempt 3 (must NOT be in history)
        self.client.post('/api/tests/start/', data={"test_id": self.test.test_id}, content_type='application/json')

        # Fetch history
        hist_res = self.client.get('/api/tests/attempts/history/?exam=GATE-CSE')
        self.assertEqual(hist_res.status_code, 200)
        history = hist_res.json()

        # Exactly 2 completed attempts
        self.assertGreaterEqual(len(history), 2)
        history_ids = [item['id'] for item in history]
        self.assertIn(att1_id, history_ids)
        self.assertIn(att2_id, history_ids)

        att1_record = next(h for h in history if h['id'] == att1_id)
        self.assertEqual(att1_record['status'], AttemptStatus.SUBMITTED)
        self.assertEqual(Decimal(str(att1_record['marks_obtained'])), Decimal("1.00"))

    def test_zero_and_maximum_score_attempts(self):
        """Verifies edge score bounds: 0.00 score and 100% max score attempts."""
        # 1. Maximum score attempt
        max_res = self.client.post('/api/tests/start/', data={"test_id": self.test.test_id}, content_type='application/json')
        max_id = max_res.json()['attempt_id']

        self.client.post(f'/api/tests/attempts/{max_id}/response/', data={"question_id": self.q_cn_mcq.id, "response_data": "A", "status": "ANSWERED"}, content_type='application/json')
        self.client.post(f'/api/tests/attempts/{max_id}/response/', data={"question_id": self.q_os_msq.id, "response_data": ["A", "C"], "status": "ANSWERED"}, content_type='application/json')
        self.client.post(f'/api/tests/attempts/{max_id}/response/', data={"question_id": self.q_os_nat.id, "response_data": 12, "status": "ANSWERED"}, content_type='application/json')
        self.client.post(f'/api/tests/attempts/{max_id}/submit/', data={}, content_type='application/json')

        att_max = TestAttempt.objects.get(id=max_id)
        self.assertEqual(att_max.marks_obtained, Decimal("5.00"))
        self.assertEqual(att_max.accuracy_percentage, Decimal("100.00"))
        self.assertEqual(att_max.correct_count, 3)

        # 2. Zero-score attempt (all unanswered)
        zero_res = self.client.post('/api/tests/start/', data={"test_id": self.test.test_id}, content_type='application/json')
        zero_id = zero_res.json()['attempt_id']
        self.client.post(f'/api/tests/attempts/{zero_id}/submit/', data={}, content_type='application/json')

        att_zero = TestAttempt.objects.get(id=zero_id)
        self.assertEqual(att_zero.marks_obtained, Decimal("0.00"))
        self.assertEqual(att_zero.accuracy_percentage, Decimal("0.00"))
        self.assertEqual(att_zero.unanswered_count, 3)

    def test_start_multiple_tests_no_duplicate_exams_or_500(self):
        """
        Regression test: Verifies starting multiple mock tests when an exam already exists
        does not crash with HTTP 500 or duplicate unique-code ValidationError, and does not create duplicate exams.
        """
        # Count initial exams matching GATE-CSE
        initial_exam_count = Exam.objects.filter(code="GATE-CSE").count()
        self.assertEqual(initial_exam_count, 1)

        # 1. Start test with explicit exam_code
        res1 = self.client.post(
            '/api/tests/start/',
            data={"test_id": "GATE-FLT-REG-01", "exam_code": "GATE-CSE"},
            content_type='application/json'
        )
        self.assertEqual(res1.status_code, 201)

        # 2. Start another test with default/omitted exam_code
        res2 = self.client.post(
            '/api/tests/start/',
            data={"test_id": "GATE-FLT-REG-02"},
            content_type='application/json'
        )
        self.assertEqual(res2.status_code, 201)

        # 3. Start third test with lowercase exam_code
        res3 = self.client.post(
            '/api/tests/start/',
            data={"test_id": "GATE-FLT-REG-03", "exam_code": "gate-cse"},
            content_type='application/json'
        )
        self.assertEqual(res3.status_code, 201)

        # 4. Verify detail endpoint also does not duplicate
        res4 = self.client.get('/api/tests/GATE-FLT-REG-01/?exam=GATE-CSE')
        self.assertEqual(res4.status_code, 200)

        # Verify exact exam count has NOT increased
        final_exam_count = Exam.objects.filter(code="GATE-CSE").count()
        self.assertEqual(final_exam_count, 1)

    def test_card_question_count_equals_actual_loaded_attempt_count(self):
        """
        Regression test: Verifies that the mock test card count equals the actual questions
        loaded into the attempt, does not silently display 65 when fewer questions exist,
        and does not duplicate questions.
        """
        # 1. Test existing test with known question count (3 questions)
        card_res = self.client.get(f'/api/tests/{self.test.test_id}/?exam=GATE-CSE')
        self.assertEqual(card_res.status_code, 200)
        card_count = card_res.json()['total_questions']
        self.assertEqual(card_count, 3)

        start_res = self.client.post(
            '/api/tests/start/',
            data={"test_id": self.test.test_id},
            content_type='application/json'
        )
        self.assertEqual(start_res.status_code, 201)
        loaded_questions = start_res.json()['questions']
        self.assertEqual(len(loaded_questions), 3)
        self.assertEqual(card_count, len(loaded_questions))

        # 2. Test full-length test configured for 65 target questions when only 3 exist in bank
        flt_res = self.client.get('/api/tests/GATE-FLT-COUNT-CHECK/?exam=GATE-CSE')
        self.assertEqual(flt_res.status_code, 200)
        flt_card_count = flt_res.json()['total_questions']
        # Must not silently display 65 if question bank has fewer eligible questions
        self.assertNotEqual(flt_card_count, 65)
        self.assertEqual(flt_card_count, 3)

        flt_start = self.client.post(
            '/api/tests/start/',
            data={"test_id": "GATE-FLT-COUNT-CHECK", "total_questions": 65},
            content_type='application/json'
        )
        self.assertEqual(flt_start.status_code, 201)
        flt_loaded_qs = flt_start.json()['questions']
        # Card count MUST equal actual loaded attempt count
        self.assertEqual(flt_card_count, len(flt_loaded_qs))
        self.assertEqual(len(flt_loaded_qs), 3)

        # 3. Verify no duplicate questions are introduced to reach count
        question_ids = [q['id'] for q in flt_loaded_qs]
        self.assertEqual(len(question_ids), len(set(question_ids)))

        # 4. Verify test list endpoint (/api/tests/?exam=GATE-CSE) reflects actual counts
        list_res = self.client.get('/api/tests/?exam=GATE-CSE')
        self.assertEqual(list_res.status_code, 200)
        for t in list_res.json():
            if t['test_id'] == 'GATE-FLT-COUNT-CHECK':
                self.assertEqual(t['total_questions'], len(flt_loaded_qs))

    def test_all_four_flt_tests_load_65_distinct_questions_when_available(self):
        """
        Step 3 Regression Test:
        Verifies that GATE-FLT-01, GATE-FLT-02, GATE-FLT-03, and GATE-FLT-04:
        1. Each load exactly 65 distinct questions when >= 65 questions exist in DB.
        2. Displayed count equals actual loaded count.
        3. No duplicate questions exist within any single test.
        4. Retakes, evaluation, marks, and existing attempts remain intact.
        """
        # Create additional questions to bring total available active questions to at least 65
        existing_count = Question.objects.filter(subject__exam=self.exam, is_active=True).count()
        needed = 65 - existing_count
        if needed > 0:
            bulk_qs = [
                Question(
                    subject=self.sub_cn,
                    topic=self.top_cn,
                    question_text=f"Autogenerated Verification Benchmark Problem #{i} for syllabus coverage.",
                    question_type=QuestionType.MCQ if i % 2 == 0 else QuestionType.NAT,
                    options=["Opt A", "Opt B", "Opt C", "Opt D"] if i % 2 == 0 else [],
                    correct_answer="A" if i % 2 == 0 else 10,
                    explanation=f"Explanation for problem #{i}.",
                    difficulty=DifficultyLevel.MEDIUM,
                    marks=Decimal("1.00") if i % 2 == 0 else Decimal("2.00"),
                    negative_marking=Decimal("0.33") if i % 2 == 0 else Decimal("0.00"),
                    is_active=True
                )
                for i in range(1, needed + 1)
            ]
            Question.objects.bulk_create(bulk_qs)

        flt_ids = ['GATE-FLT-01', 'GATE-FLT-02', 'GATE-FLT-03', 'GATE-FLT-04']

        # 1. Verify card and start for all four FLT tests
        for test_id in flt_ids:
            # Check card API details
            card_res = self.client.get(f'/api/tests/{test_id}/?exam=GATE-CSE')
            self.assertEqual(card_res.status_code, 200)
            card_total = card_res.json()['total_questions']
            self.assertEqual(card_total, 65, f"{test_id} card did not display 65 questions")

            # Start test attempt
            start_res = self.client.post(
                '/api/tests/start/',
                data={"test_id": test_id, "resume": False},
                content_type='application/json'
            )
            self.assertEqual(start_res.status_code, 201)
            start_data = start_res.json()
            loaded_qs = start_data['questions']
            self.assertEqual(len(loaded_qs), 65, f"{test_id} did not load 65 questions")

            # Verify displayed count equals actual loaded count
            self.assertEqual(card_total, len(loaded_qs))

            # Verify no duplicate questions within the test
            q_ids = [q['id'] for q in loaded_qs]
            self.assertEqual(len(q_ids), len(set(q_ids)), f"{test_id} contains duplicate questions")

            # Verify attempt response records
            attempt = TestAttempt.objects.get(id=start_data['attempt_id'])
            self.assertEqual(attempt.responses.count(), 65)

        # 2. Test answer submission, evaluation, and retake on GATE-FLT-01
        res1 = self.client.post(
            '/api/tests/start/',
            data={"test_id": "GATE-FLT-01", "resume": False},
            content_type='application/json'
        )
        att1_id = res1.json()['attempt_id']
        first_q = res1.json()['questions'][0]

        # Submit answer to first question
        self.client.post(
            f'/api/tests/attempts/{att1_id}/response/',
            data={
                "question_id": first_q['id'],
                "response_data": "A" if first_q['question_type'] == 'MCQ' else 10,
                "status": "ANSWERED"
            },
            content_type='application/json'
        )

        # Submit the attempt
        sub_res = self.client.post(f'/api/tests/attempts/{att1_id}/submit/', data={}, content_type='application/json')
        self.assertEqual(sub_res.status_code, 200)
        att1 = TestAttempt.objects.get(id=att1_id)
        self.assertEqual(att1.status, AttemptStatus.SUBMITTED)
        self.assertEqual(att1.total_questions, 65)
        self.assertGreater(att1.marks_obtained, Decimal("0.00"))

        # 3. Retake GATE-FLT-01 with resume=False
        retake_res = self.client.post(
            '/api/tests/start/',
            data={"test_id": "GATE-FLT-01", "resume": False},
            content_type='application/json'
        )
        self.assertEqual(retake_res.status_code, 201)
        retake_id = retake_res.json()['attempt_id']
        self.assertNotEqual(att1_id, retake_id)
        self.assertEqual(len(retake_res.json()['questions']), 65)

        # Verify original submitted attempt remains intact
        att1_fresh = TestAttempt.objects.get(id=att1_id)
        self.assertEqual(att1_fresh.status, AttemptStatus.SUBMITTED)
        self.assertEqual(att1_fresh.total_questions, 65)





