import json
import os
import tempfile
from decimal import Decimal
from django.test import TestCase, Client
from django.core.exceptions import ValidationError
from django.core.management import call_command
from django.contrib.auth import get_user_model
from apps.exams.models import Exam, Subject, Topic
from .models import Question, QuestionType, DifficultyLevel, PracticeSession, Bookmark
from .admin import QuestionAdminForm


class QuestionModelTests(TestCase):
    def setUp(self):
        self.exam = Exam.objects.create(name="GATE Computer Science", code="GATE-CSE")
        self.subject = Subject.objects.create(exam=self.exam, name="Operating Systems", code="CS-02")
        self.topic = Topic.objects.create(subject=self.subject, name="CPU Scheduling")

        self.dbms_subject = Subject.objects.create(exam=self.exam, name="DBMS", code="CS-03")
        self.dbms_topic = Topic.objects.create(subject=self.dbms_subject, name="Transactions")

        # Multi-exam setup
        self.cat_exam = Exam.objects.create(name="Common Admission Test", code="CAT")
        self.cat_subject = Subject.objects.create(exam=self.cat_exam, name="Quantitative Aptitude", code="QA")
        self.cat_topic = Topic.objects.create(subject=self.cat_subject, name="Arithmetic")

    def test_mcq_valid_creation(self):
        question = Question.objects.create(
            subject=self.subject,
            topic=self.topic,
            question_text="Which CPU scheduling algorithm can lead to starvation?",
            question_type=QuestionType.MCQ,
            options=[
                {"id": "A", "text": "First-Come, First-Served"},
                {"id": "B", "text": "Round Robin"},
                {"id": "C", "text": "Shortest Job First"},
                {"id": "D", "text": "FIFO Queue"}
            ],
            correct_answer="C",
            explanation="SJF favors short jobs, potentially starving longer processes indefinitely.",
            difficulty=DifficultyLevel.EASY,
            marks=Decimal("1.00"),
            negative_marking=Decimal("0.33"),
        )
        self.assertEqual(question.question_type, QuestionType.MCQ)
        self.assertEqual(question.correct_answer, "C")
        self.assertEqual(question.marks, Decimal("1.00"))
        self.assertEqual(question.negative_marking, Decimal("0.33"))
        self.assertEqual(question.negative_marks, Decimal("0.33"))
        self.assertEqual(question.text, question.question_text)
        self.assertEqual(question.exam.code, "GATE-CSE")
        self.assertTrue(question.has_negative_marking)
        self.assertIn("[MCQ]", str(question))

    def test_mcq_validation_fails_with_insufficient_options(self):
        with self.assertRaises(ValidationError) as ctx:
            Question.objects.create(
                subject=self.subject,
                topic=self.topic,
                question_text="Invalid question with only one option",
                question_type=QuestionType.MCQ,
                options=["Only one option"],
                correct_answer="A"
            )
        self.assertIn('options', ctx.exception.message_dict)

    def test_mcq_validation_fails_with_unmatched_answer(self):
        with self.assertRaises(ValidationError) as ctx:
            Question.objects.create(
                subject=self.subject,
                topic=self.topic,
                question_text="Which algorithm is preemptive?",
                question_type=QuestionType.MCQ,
                options=["FCFS", "SJF", "Round Robin", "Priority"],
                correct_answer="Z"
            )
        self.assertIn('correct_answer', ctx.exception.message_dict)

    def test_mcq_validation_fails_with_multiple_answers(self):
        with self.assertRaises(ValidationError) as ctx:
            Question.objects.create(
                subject=self.subject,
                topic=self.topic,
                question_text="Select one correct option",
                question_type=QuestionType.MCQ,
                options=["Option 1", "Option 2"],
                correct_answer=["A", "B"]
            )
        self.assertIn('correct_answer', ctx.exception.message_dict)

    def test_msq_valid_creation(self):
        question = Question.objects.create(
            subject=self.subject,
            topic=self.topic,
            question_text="Which of the following are non-preemptive scheduling algorithms?",
            question_type=QuestionType.MSQ,
            options=[
                {"id": "A", "text": "First-Come First-Served"},
                {"id": "B", "text": "Round Robin"},
                {"id": "C", "text": "Non-preemptive SJF"},
                {"id": "D", "text": "Shortest Remaining Time First"}
            ],
            correct_answer=["A", "C"],
            explanation="FCFS and non-preemptive SJF cannot preempt a running process.",
            difficulty=DifficultyLevel.HARD,
            marks=Decimal("2.00"),
            negative_marking=Decimal("0.00")
        )
        self.assertEqual(question.correct_answer, ["A", "C"])
        self.assertFalse(question.has_negative_marking)

    def test_msq_validation_fails_with_empty_or_invalid_answers(self):
        with self.assertRaises(ValidationError) as ctx:
            Question.objects.create(
                subject=self.subject,
                topic=self.topic,
                question_text="Invalid MSQ with empty answer",
                question_type=QuestionType.MSQ,
                options=["Option 1", "Option 2"],
                correct_answer=[]
            )
        self.assertIn('correct_answer', ctx.exception.message_dict)

        with self.assertRaises(ValidationError) as ctx:
            Question.objects.create(
                subject=self.subject,
                topic=self.topic,
                question_text="Invalid MSQ with nonexistent key",
                question_type=QuestionType.MSQ,
                options=["Option 1", "Option 2"],
                correct_answer=["A", "X"]
            )
        self.assertIn('correct_answer', ctx.exception.message_dict)

    def test_nat_valid_creation_with_number_and_range(self):
        # Exact number NAT
        q_exact = Question.objects.create(
            subject=self.subject,
            topic=self.topic,
            question_text="What is the average waiting time in ms for given burst times?",
            question_type=QuestionType.NAT,
            options=[],
            correct_answer=14.5,
            marks=Decimal("2.00"),
            negative_marking=Decimal("0.00")
        )
        self.assertEqual(q_exact.correct_answer, 14.5)
        self.assertEqual(q_exact.options, [])

        # Range NAT
        q_range = Question.objects.create(
            subject=self.subject,
            topic=self.topic,
            question_text="Find the CPU utilization percentage (45% to 47.5%).",
            question_type=QuestionType.NAT,
            options=[],
            correct_answer={"min": 45.0, "max": 47.5},
            marks=Decimal("2.00"),
            negative_marking=Decimal("0.00")
        )
        self.assertEqual(q_range.correct_answer, {"min": 45.0, "max": 47.5})

    def test_nat_validation_fails_when_options_provided(self):
        with self.assertRaises(ValidationError) as ctx:
            Question.objects.create(
                subject=self.subject,
                topic=self.topic,
                question_text="NAT questions must not have options",
                question_type=QuestionType.NAT,
                options=["Option A", "Option B"],
                correct_answer=42
            )
        self.assertIn('options', ctx.exception.message_dict)

    def test_nat_validation_fails_with_invalid_range_or_non_number(self):
        with self.assertRaises(ValidationError) as ctx:
            Question.objects.create(
                subject=self.subject,
                topic=self.topic,
                question_text="NAT with min > max",
                question_type=QuestionType.NAT,
                options=[],
                correct_answer={"min": 50, "max": 40}
            )
        self.assertIn('correct_answer', ctx.exception.message_dict)

        with self.assertRaises(ValidationError) as ctx:
            Question.objects.create(
                subject=self.subject,
                topic=self.topic,
                question_text="NAT with non-number answer",
                question_type=QuestionType.NAT,
                options=[],
                correct_answer="not-a-number"
            )
        self.assertIn('correct_answer', ctx.exception.message_dict)

    def test_marks_and_negative_marking_validation(self):
        with self.assertRaises(ValidationError) as ctx:
            Question.objects.create(
                subject=self.subject,
                topic=self.topic,
                question_text="Sample text",
                question_type=QuestionType.NAT,
                options=[],
                correct_answer=10,
                marks=Decimal("0.00")
            )
        self.assertIn('marks', ctx.exception.message_dict)

        with self.assertRaises(ValidationError) as ctx:
            Question.objects.create(
                subject=self.subject,
                topic=self.topic,
                question_text="Sample text",
                question_type=QuestionType.NAT,
                options=[],
                correct_answer=10,
                marks=Decimal("1.00"),
                negative_marking=Decimal("-0.50")
            )
        self.assertIn('negative_marking', ctx.exception.message_dict)

        with self.assertRaises(ValidationError) as ctx:
            Question.objects.create(
                subject=self.subject,
                topic=self.topic,
                question_text="Sample text",
                question_type=QuestionType.NAT,
                options=[],
                correct_answer=10,
                marks=Decimal("1.00"),
                negative_marking=Decimal("2.00")
            )
        self.assertIn('negative_marking', ctx.exception.message_dict)

    def test_topic_subject_consistency(self):
        with self.assertRaises(ValidationError) as ctx:
            Question.objects.create(
                subject=self.subject,
                topic=self.dbms_topic,
                question_text="Mismatched subject-topic question",
                question_type=QuestionType.NAT,
                options=[],
                correct_answer=5
            )
        self.assertIn('topic', ctx.exception.message_dict)

    def test_missing_topic_raises_validation_error(self):
        with self.assertRaises(ValidationError) as ctx:
            Question.objects.create(
                subject=self.subject,
                topic=None,
                question_text="Question without topic",
                question_type=QuestionType.NAT,
                options=[],
                correct_answer=10
            )
        self.assertIn('topic', ctx.exception.message_dict)

    def test_duplicate_options_in_mcq_raises_validation_error(self):
        with self.assertRaises(ValidationError) as ctx:
            Question.objects.create(
                subject=self.subject,
                topic=self.topic,
                question_text="MCQ with duplicate options",
                question_type=QuestionType.MCQ,
                options=["Option A", "Option A"],
                correct_answer="A"
            )
        self.assertIn('options', ctx.exception.message_dict)

    def test_duplicate_options_in_msq_raises_validation_error(self):
        with self.assertRaises(ValidationError) as ctx:
            Question.objects.create(
                subject=self.subject,
                topic=self.topic,
                question_text="MSQ with duplicate options",
                question_type=QuestionType.MSQ,
                options=["Option A", "Option A"],
                correct_answer=["A"]
            )
        self.assertIn('options', ctx.exception.message_dict)

    def test_duplicate_keys_in_msq_correct_answer_raises_validation_error(self):
        with self.assertRaises(ValidationError) as ctx:
            Question.objects.create(
                subject=self.subject,
                topic=self.topic,
                question_text="MSQ with duplicate answer keys",
                question_type=QuestionType.MSQ,
                options=["Option A", "Option B", "Option C"],
                correct_answer=["A", "A"]
            )
        self.assertIn('correct_answer', ctx.exception.message_dict)

    def test_short_question_text_raises_validation_error(self):
        with self.assertRaises(ValidationError) as ctx:
            Question.objects.create(
                subject=self.subject,
                topic=self.topic,
                question_text="Hi",
                question_type=QuestionType.NAT,
                options=[],
                correct_answer=10
            )
        self.assertIn('question_text', ctx.exception.message_dict)

    def test_auto_assign_subject_from_topic(self):
        q = Question(
            topic=self.topic,
            question_text="Auto assigned subject question",
            question_type=QuestionType.NAT,
            options=[],
            correct_answer=5
        )
        q.save()
        self.assertEqual(q.subject, self.subject)

    def test_multi_exam_readiness(self):
        q_gate = Question.objects.create(
            subject=self.subject,
            topic=self.topic,
            question_text="GATE specific question",
            question_type=QuestionType.NAT,
            correct_answer=100
        )
        q_cat = Question.objects.create(
            subject=self.cat_subject,
            topic=self.cat_topic,
            question_text="CAT arithmetic percentage question",
            question_type=QuestionType.MCQ,
            options=["10%", "20%", "30%", "40%"],
            correct_answer="B",
            marks=Decimal("3.00"),
            negative_marking=Decimal("1.00")
        )

        gate_questions = Question.objects.filter(subject__exam=self.exam)
        cat_questions = Question.objects.filter(subject__exam=self.cat_exam)

        self.assertIn(q_gate, gate_questions)
        self.assertNotIn(q_cat, gate_questions)
        self.assertIn(q_cat, cat_questions)


class QuestionAdminIntegrationTests(TestCase):
    def setUp(self):
        self.client = Client()
        User = get_user_model()
        self.admin_user = User.objects.create_superuser(
            username='admin',
            email='admin@example.com',
            password='password123'
        )
        self.client.login(username='admin', password='password123')

        self.exam = Exam.objects.create(name="GATE CSE", code="GATE-CSE")
        self.subject = Subject.objects.create(exam=self.exam, name="Operating Systems", code="CS-02")
        self.topic = Topic.objects.create(subject=self.subject, name="Virtual Memory")

        self.question = Question.objects.create(
            subject=self.subject,
            topic=self.topic,
            question_text="What is thrashing in OS?",
            question_type=QuestionType.MCQ,
            options=["High paging activity", "Low CPU usage", "Deadlock", "Process termination"],
            correct_answer="A",
            difficulty=DifficultyLevel.MEDIUM,
            marks=Decimal("1.00"),
            negative_marking=Decimal("0.33")
        )

    def test_admin_changelist_and_filters(self):
        response = self.client.get('/admin/questions/question/')
        self.assertEqual(response.status_code, 200)

        response_sub = self.client.get(f'/admin/questions/question/?subject__id__exact={self.subject.id}')
        self.assertEqual(response_sub.status_code, 200)
        self.assertContains(response_sub, "What is thrashing in OS?")

        response_type = self.client.get('/admin/questions/question/?question_type__exact=MCQ')
        self.assertEqual(response_type.status_code, 200)
        self.assertContains(response_type, "What is thrashing in OS?")

        response_diff = self.client.get('/admin/questions/question/?difficulty__exact=MEDIUM')
        self.assertEqual(response_diff.status_code, 200)
        self.assertContains(response_diff, "What is thrashing in OS?")

    def test_admin_form_shorthand_cleaning(self):
        form = QuestionAdminForm(data={
            'subject': self.subject.id,
            'topic': self.topic.id,
            'question_text': 'Form cleaned question',
            'question_type': 'MCQ',
            'options': '["Opt A", "Opt B"]',
            'correct_answer': 'A',
            'difficulty': 'MEDIUM',
            'marks': '1.00',
            'negative_marking': '0.33',
            'is_active': True,
        })
        self.assertTrue(form.is_valid(), form.errors)
        instance = form.save()
        self.assertEqual(instance.correct_answer, 'A')


class QuestionSerializerTests(TestCase):
    def test_question_serializer(self):
        from .serializers import QuestionSerializer
        exam = Exam.objects.create(name="GATE CSE", code="GATE-CSE")
        subject = Subject.objects.create(exam=exam, name="Operating Systems", code="CS-02")
        topic = Topic.objects.create(subject=subject, name="Deadlock")
        question = Question.objects.create(
            subject=subject,
            topic=topic,
            question_text="What is banker's algorithm used for?",
            question_type=QuestionType.MCQ,
            options=["Deadlock avoidance", "Deadlock detection", "Deadlock recovery", "Deadlock ignorance"],
            correct_answer="A",
            difficulty=DifficultyLevel.MEDIUM,
            marks=Decimal("1.00"),
            negative_marking=Decimal("0.33")
        )
        serializer = QuestionSerializer(question)
        data = serializer.data
        self.assertEqual(data['subject_name'], "Operating Systems")
        self.assertEqual(data['topic_name'], "Deadlock")
        self.assertEqual(data['exam_code'], "GATE-CSE")
        self.assertEqual(data['correct_answer'], "A")
        self.assertEqual(data['marks'], "1.00")
        self.assertEqual(data['negative_marking'], "0.33")


class QuestionAPITests(TestCase):
    def setUp(self):
        self.client = Client()
        self.exam = Exam.objects.create(name="GATE Computer Science", code="GATE-CSE")
        self.cat_exam = Exam.objects.create(name="Common Admission Test", code="CAT")

        self.os_sub = Subject.objects.create(exam=self.exam, name="Operating Systems", code="CS-02")
        self.algo_sub = Subject.objects.create(exam=self.exam, name="Algorithms", code="CS-01")
        self.qa_sub = Subject.objects.create(exam=self.cat_exam, name="Quantitative Aptitude", code="QA")

        self.vm_top = Topic.objects.create(subject=self.os_sub, name="Virtual Memory")
        self.graph_top = Topic.objects.create(subject=self.algo_sub, name="Graph Algorithms")

        # Create sample questions
        self.q1_mcq = Question.objects.create(
            subject=self.os_sub,
            topic=self.vm_top,
            question_text="What causes thrashing?",
            question_type=QuestionType.MCQ,
            options=["High paging", "Low I/O", "Zero RAM", "Fast CPU"],
            correct_answer="A",
            difficulty=DifficultyLevel.EASY,
            marks=Decimal("1.00"),
            negative_marking=Decimal("0.33"),
            is_active=True
        )
        self.q2_msq = Question.objects.create(
            subject=self.algo_sub,
            topic=self.graph_top,
            question_text="Which of the following find shortest paths?",
            question_type=QuestionType.MSQ,
            options=["Dijkstra", "Bellman-Ford", "Floyd-Warshall", "Bubble Sort"],
            correct_answer=["A", "B", "C"],
            difficulty=DifficultyLevel.HARD,
            marks=Decimal("2.00"),
            negative_marking=Decimal("0.00"),
            is_active=True
        )
        self.q3_nat = Question.objects.create(
            subject=self.os_sub,
            topic=self.vm_top,
            question_text="Calculate effective memory access time in nanoseconds.",
            question_type=QuestionType.NAT,
            options=[],
            correct_answer=120.5,
            difficulty=DifficultyLevel.MEDIUM,
            marks=Decimal("2.00"),
            negative_marking=Decimal("0.00"),
            is_active=True
        )
        self.qa_top = Topic.objects.create(subject=self.qa_sub, name="Arithmetic & Percentages")

        self.q_cat = Question.objects.create(
            subject=self.qa_sub,
            topic=self.qa_top,
            question_text="Find the percentage increase from 80 to 100.",
            question_type=QuestionType.NAT,
            options=[],
            correct_answer=25,
            difficulty=DifficultyLevel.EASY,
            marks=Decimal("3.00"),
            negative_marking=Decimal("1.00"),
            is_active=True
        )
        self.q_inactive = Question.objects.create(
            subject=self.os_sub,
            topic=self.vm_top,
            question_text="Inactive deprecated question",
            question_type=QuestionType.NAT,
            options=[],
            correct_answer=0,
            is_active=False
        )

    def test_list_questions_pagination(self):
        response = self.client.get('/api/questions/')
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn('count', data)
        self.assertIn('total_pages', data)
        self.assertIn('current_page', data)
        self.assertIn('page_size', data)
        self.assertIn('results', data)
        # Inactive question must be excluded
        self.assertEqual(data['count'], 4)
        texts = [q['question_text'] for q in data['results']]
        self.assertNotIn("Inactive deprecated question", texts)

    def test_retrieve_question_detail(self):
        response = self.client.get(f'/api/questions/{self.q1_mcq.id}/')
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['id'], self.q1_mcq.id)
        self.assertEqual(data['question_text'], "What causes thrashing?")
        self.assertEqual(data['correct_answer'], "A")
        self.assertEqual(data['subject_name'], "Operating Systems")
        self.assertEqual(data['exam_code'], "GATE-CSE")

    def test_retrieve_inactive_question_returns_404(self):
        response = self.client.get(f'/api/questions/{self.q_inactive.id}/')
        self.assertEqual(response.status_code, 404)

    def test_retrieve_nonexistent_question_returns_404(self):
        response = self.client.get('/api/questions/999999/')
        self.assertEqual(response.status_code, 404)

    def test_filter_questions_by_exam(self):
        # By exam code
        res_code = self.client.get('/api/questions/?exam=GATE-CSE')
        self.assertEqual(res_code.status_code, 200)
        data = res_code.json()
        self.assertEqual(data['count'], 3)

        # By exam ID
        res_id = self.client.get(f'/api/questions/?exam={self.cat_exam.id}')
        self.assertEqual(res_id.status_code, 200)
        self.assertEqual(res_id.json()['count'], 1)

    def test_filter_questions_by_subject(self):
        # By subject name
        res_name = self.client.get('/api/questions/?subject=Operating Systems')
        self.assertEqual(res_name.status_code, 200)
        self.assertEqual(res_name.json()['count'], 2)

        # By subject ID
        res_id = self.client.get(f'/api/questions/?subject={self.algo_sub.id}')
        self.assertEqual(res_id.status_code, 200)
        self.assertEqual(res_id.json()['count'], 1)

    def test_filter_questions_by_topic(self):
        res_topic = self.client.get('/api/questions/?topic=Virtual Memory')
        self.assertEqual(res_topic.status_code, 200)
        self.assertEqual(res_topic.json()['count'], 2)

    def test_filter_questions_by_question_type(self):
        res_mcq = self.client.get('/api/questions/?question_type=MCQ')
        self.assertEqual(res_mcq.status_code, 200)
        self.assertEqual(res_mcq.json()['count'], 1)

        res_msq = self.client.get('/api/questions/?question_type=MSQ')
        self.assertEqual(res_msq.status_code, 200)
        self.assertEqual(res_msq.json()['count'], 1)

        res_nat = self.client.get('/api/questions/?question_type=NAT')
        self.assertEqual(res_nat.status_code, 200)
        self.assertEqual(res_nat.json()['count'], 2)

    def test_filter_questions_by_difficulty(self):
        res_easy = self.client.get('/api/questions/?difficulty=Easy')
        self.assertEqual(res_easy.status_code, 200)
        self.assertEqual(res_easy.json()['count'], 2)

        res_hard = self.client.get('/api/questions/?difficulty=Hard')
        self.assertEqual(res_hard.status_code, 200)
        self.assertEqual(res_hard.json()['count'], 1)

    def test_invalid_filter_values_return_400(self):
        res_type = self.client.get('/api/questions/?question_type=INVALID_TYPE')
        self.assertEqual(res_type.status_code, 400)
        self.assertIn('question_type', res_type.json())

        res_diff = self.client.get('/api/questions/?difficulty=SUPER_HARD')
        self.assertEqual(res_diff.status_code, 400)
        self.assertIn('difficulty', res_diff.json())

    def test_custom_page_size(self):
        res = self.client.get('/api/questions/?page_size=2')
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(len(data['results']), 2)
        self.assertEqual(data['total_pages'], 2)
        self.assertIsNotNone(data['next'])


class QuestionImportCommandTests(TestCase):
    def setUp(self):
        self.valid_data = {
            "exam": "GATE-CSE",
            "questions": [
                {
                    "subject": "Theory of Computation",
                    "topic": "Context-Free Grammars",
                    "question_text": "Is the emptiness problem for CFLs decidable?",
                    "question_type": "MCQ",
                    "options": [
                        {"id": "A", "text": "Yes"},
                        {"id": "B", "text": "No"},
                        {"id": "C", "text": "Undecidable"},
                        {"id": "D", "text": "Semi-decidable"}
                    ],
                    "correct_answer": "A",
                    "explanation": "Emptiness of CFL is decidable using CFG reduction algorithms.",
                    "difficulty": "Medium",
                    "marks": 1.0,
                    "negative_marking": 0.33
                },
                {
                    "subject": "Computer Networks",
                    "topic": "IP Subnetting",
                    "question_text": "Given CIDR prefix /28, how many usable host addresses are available per subnet?",
                    "question_type": "NAT",
                    "options": [],
                    "correct_answer": 14,
                    "explanation": "2^(32-28) - 2 = 16 - 2 = 14 usable host IPs.",
                    "difficulty": "Easy",
                    "marks": 1.0,
                    "negative_marking": 0.0
                }
            ]
        }

    def test_successful_import_and_duplicate_prevention(self):
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False, encoding='utf-8') as tf:
            json.dump(self.valid_data, tf)
            tf_path = tf.name

        try:
            # First run: should successfully import 2 questions
            call_command('import_questions', tf_path)
            self.assertEqual(Question.objects.count(), 2)
            self.assertTrue(Subject.objects.filter(name="Theory of Computation").exists())
            self.assertTrue(Subject.objects.filter(name="Computer Networks").exists())

            # Second run: duplicate prevention should skip both questions!
            call_command('import_questions', tf_path)
            self.assertEqual(Question.objects.count(), 2)
        finally:
            if os.path.exists(tf_path):
                os.remove(tf_path)


class QuestionVariationWorkflowTests(TestCase):
    def test_variation_generation_and_validation(self):
        from .variations import generate_variations_for_review
        variations = generate_variations_for_review()
        self.assertGreaterEqual(len(variations), 3)

        types_found = set()
        for item in variations:
            self.assertTrue(item.get('is_variation'))
            self.assertEqual(item.get('review_status'), 'PENDING_REVIEW')
            self.assertIn('source_pyq_concept', item)
            self.assertIn('variation_type', item)

            q_data = item['question']
            types_found.add(q_data['question_type'])
            self.assertIsNotNone(q_data['correct_answer'])
            self.assertGreater(len(q_data['question_text']), 10)
            self.assertGreater(len(q_data['explanation']), 10)

        # MCQ, MSQ, and NAT must all be supported
        self.assertIn('MCQ', types_found)
        self.assertIn('MSQ', types_found)
        self.assertIn('NAT', types_found)

    def test_variation_import_review_workflow(self):
        from .variations import generate_variations_for_review
        variations = generate_variations_for_review()

        # 1. Unapproved variations should be skipped during import
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False, encoding='utf-8') as tf:
            json.dump(variations, tf)
            pending_path = tf.name

        try:
            call_command('import_questions', pending_path)
            self.assertEqual(Question.objects.count(), 0)
        finally:
            if os.path.exists(pending_path):
                os.remove(pending_path)

        # 2. Approved variations should be imported cleanly
        for item in variations:
            item['review_status'] = 'APPROVED'
            item['reviewed_by'] = 'Faculty Reviewer'

        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False, encoding='utf-8') as tf:
            json.dump(variations, tf)
            approved_path = tf.name

        try:
            call_command('import_questions', approved_path)
            self.assertEqual(Question.objects.count(), len(variations))

            # 3. Duplicate prevention: second run should skip all
            call_command('import_questions', approved_path)
            self.assertEqual(Question.objects.count(), len(variations))
        finally:
            if os.path.exists(approved_path):
                os.remove(approved_path)


class PYQIntegrationTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.exam = Exam.objects.create(name="Graduate Aptitude Test in Engineering - CSE", code="GATE-CSE")
        self.sub_os = Subject.objects.create(exam=self.exam, name="Operating Systems", code="OS")
        self.top_os = Topic.objects.create(subject=self.sub_os, name="Virtual Memory & Paging")

        self.sub_cn = Subject.objects.create(exam=self.exam, name="Computer Networks", code="CN")
        self.top_cn = Topic.objects.create(subject=self.sub_cn, name="Transport Layer")

    def test_year_wise_organization_and_mock_test_creation(self):
        """Verifies that importing PYQs with a year organizes them into a year-wise Mock Test without schema changes."""
        from apps.tests.models import MockTest

        sample_pyq_data = {
            "exam": "GATE-CSE",
            "year": 2024,
            "paper_title": "GATE CSE 2024 Official Paper",
            "test_id": "GATE-CSE-2024",
            "questions": [
                {
                  "id": "PYQ-2024-01",
                  "question_text": "What is the size of the outer page table in bytes for 4KB pages?",
                  "question_type": "NAT",
                  "options": [],
                  "correct_answer": 4096,
                  "explanation": "Calculated via 2-level paging parameters.",
                  "difficulty": "MEDIUM",
                  "marks": "2.00",
                  "negative_marking": "0.00",
                  "subject": "Operating Systems",
                  "topic": "Virtual Memory & Paging"
                },
                {
                  "id": "PYQ-2024-02",
                  "question_text": "Which TCP flags are used in three-way handshake?",
                  "question_type": "MSQ",
                  "options": ["SYN", "ACK", "FIN", "RST"],
                  "correct_answer": ["A", "B"],
                  "explanation": "SYN and ACK are used during handshake.",
                  "difficulty": "EASY",
                  "marks": "1.00",
                  "negative_marking": "0.00",
                  "subject": "Computer Networks",
                  "topic": "Transport Layer"
                }
            ]
        }

        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False, encoding='utf-8') as tf:
            json.dump(sample_pyq_data, tf)
            json_path = tf.name

        try:
            call_command('import_questions', json_path)

            # Verify questions imported
            self.assertEqual(Question.objects.count(), 2)

            # Verify MockTest created and linked
            mock_test = MockTest.objects.filter(test_id="GATE-CSE-2024").first()
            self.assertIsNotNone(mock_test)
            self.assertEqual(mock_test.total_questions, 2)
            self.assertEqual(mock_test.total_marks, Decimal("3.00"))
            self.assertEqual(mock_test.questions.count(), 2)

            # Verify Question Bank API year filtering
            res = self.client.get('/api/questions/?year=2024')
            self.assertEqual(res.status_code, 200)
            self.assertEqual(res.json()['count'], 2)

            # Verify Year + Subject filtering
            res_os = self.client.get('/api/questions/?year=2024&subject=Operating+Systems')
            self.assertEqual(res_os.status_code, 200)
            self.assertEqual(res_os.json()['count'], 1)

            # Verify Year + Type filtering
            res_nat = self.client.get('/api/questions/?year=2024&type=NAT')
            self.assertEqual(res_nat.status_code, 200)
            self.assertEqual(res_nat.json()['count'], 1)
            self.assertEqual(res_nat.json()['results'][0]['question_type'], 'NAT')

            # Verify Years list API
            res_years = self.client.get('/api/questions/years/?exam=GATE-CSE')
            self.assertEqual(res_years.status_code, 200)
            years_data = res_years.json()['years']
            self.assertTrue(any(y['year'] == 2024 and y['question_count'] == 2 for y in years_data))
        finally:
            if os.path.exists(json_path):
                os.remove(json_path)

    def test_revised_official_answer_key_safeguards(self):
        """Verifies revised answer keys are flagged for manual review and not silently overwritten without flag."""
        # 1. Initial import with answer "A"
        initial_q = {
            "exam": "GATE-CSE",
            "year": 2023,
            "questions": [
                {
                  "id": "PYQ-2023-DISC",
                  "question_text": "Which algorithm is non-preemptive among the following?",
                  "question_type": "MCQ",
                  "options": ["FCFS", "Round Robin", "SRTF", "Preemptive Priority"],
                  "correct_answer": "A",
                  "explanation": "Initial official answer key.",
                  "marks": "1.00",
                  "negative_marking": "0.33",
                  "subject": "Operating Systems",
                  "topic": "Virtual Memory & Paging"
                }
            ]
        }
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False, encoding='utf-8') as tf:
            json.dump(initial_q, tf)
            init_path = tf.name

        try:
            call_command('import_questions', init_path)
            q = Question.objects.get(question_text=initial_q['questions'][0]['question_text'])
            self.assertEqual(q.correct_answer, "A")

            # 2. Re-import with a conflicting revised answer "B" WITHOUT --update-answers
            revised_q = {
                "exam": "GATE-CSE",
                "year": 2023,
                "questions": [
                    {
                      "id": "PYQ-2023-DISC",
                      "question_text": "Which algorithm is non-preemptive among the following?",
                      "question_type": "MCQ",
                      "options": ["FCFS", "Round Robin", "SRTF", "Preemptive Priority"],
                      "correct_answer": "B",
                      "explanation": "Revised challenge key.",
                      "marks": "1.00",
                      "negative_marking": "0.33",
                      "subject": "Operating Systems",
                      "topic": "Virtual Memory & Paging"
                    }
                ]
            }
            with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False, encoding='utf-8') as tf2:
                json.dump(revised_q, tf2)
                revised_path = tf2.name

            try:
                # Should detect discrepancy and NOT silently overwrite
                call_command('import_questions', revised_path)
                q.refresh_from_db()
                self.assertEqual(q.correct_answer, "A")  # Preserved!

                # 3. Now re-import WITH --update-answers
                call_command('import_questions', revised_path, update_answers=True)
                q.refresh_from_db()
                self.assertEqual(q.correct_answer, "B")  # Updated cleanly!
                self.assertEqual(q.explanation, "Revised challenge key.")
            finally:
                if os.path.exists(revised_path):
                    os.remove(revised_path)
        finally:
            if os.path.exists(init_path):
                os.remove(init_path)

    def test_pyqs_in_mock_test_engine_security(self):
        """Verifies PYQ mock tests can be taken through the engine without leaking answers."""
        sample_pyq_data = {
            "exam": "GATE-CSE",
            "year": 2024,
            "paper_title": "GATE CSE 2024 Official Paper",
            "test_id": "GATE-CSE-2024",
            "questions": [
                {
                  "question_text": "Which layer does IP belong to in TCP/IP?",
                  "question_type": "MCQ",
                  "options": ["Data Link", "Network", "Transport", "Application"],
                  "correct_answer": "B",
                  "explanation": "IP is network layer.",
                  "marks": "1.00",
                  "negative_marking": "0.33",
                  "subject": "Computer Networks",
                  "topic": "Transport Layer"
                }
            ]
        }
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False, encoding='utf-8') as tf:
            json.dump(sample_pyq_data, tf)
            f_path = tf.name

        try:
            call_command('import_questions', f_path)

            # Start attempt on the PYQ test
            start_res = self.client.post('/api/tests/start/', data={"test_id": "GATE-CSE-2024"}, content_type='application/json')
            self.assertEqual(start_res.status_code, 201)
            attempt_data = start_res.json()
            attempt_id = attempt_data['attempt_id']

            # Answer and explanation must NOT be exposed
            q_payload = attempt_data['questions'][0]
            self.assertNotIn('correct_answer', q_payload)
            self.assertNotIn('explanation', q_payload)

            # Submit and verify result
            q_id = q_payload['id']
            self.client.post(
                f'/api/tests/attempts/{attempt_id}/response/',
                data={"question_id": q_id, "response_data": "B", "status": "ANSWERED"},
                content_type='application/json'
            )
            sub_res = self.client.post(f'/api/tests/attempts/{attempt_id}/submit/', data={}, content_type='application/json')
            self.assertEqual(sub_res.status_code, 200)

            # Result scorecard can now be safely retrieved
            res = self.client.get(f'/api/tests/attempts/{attempt_id}/result/')
            self.assertEqual(res.status_code, 200)
            self.assertEqual(Decimal(str(res.json()['summary']['marks_obtained'])), Decimal("1.00"))
        finally:
            if os.path.exists(f_path):
                os.remove(f_path)

    def test_invalid_records_handling(self):
        invalid_data = {
            "exam": "GATE-CSE",
            "questions": [
                {
                    # Missing question_text
                    "subject": "Operating Systems",
                    "topic": "Virtual Memory",
                    "question_type": "NAT",
                    "correct_answer": 42
                },
                {
                    # Invalid question type
                    "subject": "Operating Systems",
                    "topic": "Virtual Memory",
                    "question_text": "Some text",
                    "question_type": "UNKNOWN_TYPE",
                    "correct_answer": "A"
                },
                {
                    # Missing correct answer
                    "subject": "Operating Systems",
                    "topic": "Virtual Memory",
                    "question_text": "What is paging?",
                    "question_type": "NAT"
                },
                {
                    # NAT question with options
                    "subject": "Operating Systems",
                    "topic": "Virtual Memory",
                    "question_text": "NAT question with options",
                    "question_type": "NAT",
                    "options": ["A", "B"],
                    "correct_answer": 10
                },
                {
                    # Missing topic
                    "subject": "Operating Systems",
                    "question_text": "Question missing topic",
                    "question_type": "NAT",
                    "correct_answer": 10
                }
            ]
        }

        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False, encoding='utf-8') as tf:
            json.dump(invalid_data, tf)
            tf_path = tf.name

        try:
            # Should not crash, and should reject all 4 invalid records
            call_command('import_questions', tf_path)
            self.assertEqual(Question.objects.count(), 0)
        finally:
            if os.path.exists(tf_path):
                os.remove(tf_path)


class QuestionVariationWorkflowTests(TestCase):
    def test_variation_generation_and_validation(self):
        from .variations import generate_variations_for_review
        variations = generate_variations_for_review()
        self.assertGreaterEqual(len(variations), 3)

        types_found = set()
        for item in variations:
            self.assertTrue(item.get('is_variation'))
            self.assertEqual(item.get('review_status'), 'PENDING_REVIEW')
            self.assertIn('source_pyq_concept', item)
            self.assertIn('variation_type', item)

            q_data = item['question']
            types_found.add(q_data['question_type'])
            self.assertIsNotNone(q_data['correct_answer'])
            self.assertGreater(len(q_data['question_text']), 10)
            self.assertGreater(len(q_data['explanation']), 10)

        # MCQ, MSQ, and NAT must all be supported
        self.assertIn('MCQ', types_found)
        self.assertIn('MSQ', types_found)
        self.assertIn('NAT', types_found)

    def test_variation_import_review_workflow(self):
        from .variations import generate_variations_for_review
        variations = generate_variations_for_review()

        # 1. Unapproved variations should be skipped during import
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False, encoding='utf-8') as tf:
            json.dump(variations, tf)
            pending_path = tf.name

        try:
            call_command('import_questions', pending_path)
            self.assertEqual(Question.objects.count(), 0)
        finally:
            if os.path.exists(pending_path):
                os.remove(pending_path)

        # 2. Approved variations should be imported cleanly
        for item in variations:
            item['review_status'] = 'APPROVED'
            item['reviewed_by'] = 'Faculty Reviewer'

        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False, encoding='utf-8') as tf:
            json.dump(variations, tf)
            approved_path = tf.name

        try:
            call_command('import_questions', approved_path)
            self.assertEqual(Question.objects.count(), len(variations))

            # 3. Duplicate prevention: second run should skip all
            call_command('import_questions', approved_path)
            self.assertEqual(Question.objects.count(), len(variations))
        finally:
            if os.path.exists(approved_path):
                os.remove(approved_path)


class PYQIntegrationTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.exam = Exam.objects.create(name="Graduate Aptitude Test in Engineering - CSE", code="GATE-CSE")
        self.sub_os = Subject.objects.create(exam=self.exam, name="Operating Systems", code="OS")
        self.top_os = Topic.objects.create(subject=self.sub_os, name="Virtual Memory & Paging")

        self.sub_cn = Subject.objects.create(exam=self.exam, name="Computer Networks", code="CN")
        self.top_cn = Topic.objects.create(subject=self.sub_cn, name="Transport Layer")

    def test_year_wise_organization_and_mock_test_creation(self):
        """Verifies that importing PYQs with a year organizes them into a year-wise Mock Test without schema changes."""
        from apps.tests.models import MockTest

        sample_pyq_data = {
            "exam": "GATE-CSE",
            "year": 2024,
            "paper_title": "GATE CSE 2024 Official Paper",
            "test_id": "GATE-CSE-2024",
            "questions": [
                {
                  "id": "PYQ-2024-01",
                  "question_text": "What is the size of the outer page table in bytes for 4KB pages?",
                  "question_type": "NAT",
                  "options": [],
                  "correct_answer": 4096,
                  "explanation": "Calculated via 2-level paging parameters.",
                  "difficulty": "MEDIUM",
                  "marks": "2.00",
                  "negative_marking": "0.00",
                  "subject": "Operating Systems",
                  "topic": "Virtual Memory & Paging"
                },
                {
                  "id": "PYQ-2024-02",
                  "question_text": "Which TCP flags are used in three-way handshake?",
                  "question_type": "MSQ",
                  "options": ["SYN", "ACK", "FIN", "RST"],
                  "correct_answer": ["A", "B"],
                  "explanation": "SYN and ACK are used during handshake.",
                  "difficulty": "EASY",
                  "marks": "1.00",
                  "negative_marking": "0.00",
                  "subject": "Computer Networks",
                  "topic": "Transport Layer"
                }
            ]
        }

        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False, encoding='utf-8') as tf:
            json.dump(sample_pyq_data, tf)
            json_path = tf.name

        try:
            call_command('import_questions', json_path)

            # Verify questions imported
            self.assertEqual(Question.objects.count(), 2)

            # Verify MockTest created and linked
            mock_test = MockTest.objects.filter(test_id="GATE-CSE-2024").first()
            self.assertIsNotNone(mock_test)
            self.assertEqual(mock_test.total_questions, 2)
            self.assertEqual(mock_test.total_marks, Decimal("3.00"))
            self.assertEqual(mock_test.questions.count(), 2)

            # Verify Question Bank API year filtering
            res = self.client.get('/api/questions/?year=2024')
            self.assertEqual(res.status_code, 200)
            self.assertEqual(res.json()['count'], 2)

            # Verify Year + Subject filtering
            res_os = self.client.get('/api/questions/?year=2024&subject=Operating+Systems')
            self.assertEqual(res_os.status_code, 200)
            self.assertEqual(res_os.json()['count'], 1)

            # Verify Year + Type filtering
            res_nat = self.client.get('/api/questions/?year=2024&type=NAT')
            self.assertEqual(res_nat.status_code, 200)
            self.assertEqual(res_nat.json()['count'], 1)
            self.assertEqual(res_nat.json()['results'][0]['question_type'], 'NAT')

            # Verify Years list API
            res_years = self.client.get('/api/questions/years/?exam=GATE-CSE')
            self.assertEqual(res_years.status_code, 200)
            years_data = res_years.json()['years']
            self.assertTrue(any(y['year'] == 2024 and y['question_count'] == 2 for y in years_data))
        finally:
            if os.path.exists(json_path):
                os.remove(json_path)

    def test_revised_official_answer_key_safeguards(self):
        """Verifies revised answer keys are flagged for manual review and not silently overwritten without flag."""
        # 1. Initial import with answer "A"
        initial_q = {
            "exam": "GATE-CSE",
            "year": 2023,
            "questions": [
                {
                  "id": "PYQ-2023-DISC",
                  "question_text": "Which algorithm is non-preemptive among the following?",
                  "question_type": "MCQ",
                  "options": ["FCFS", "Round Robin", "SRTF", "Preemptive Priority"],
                  "correct_answer": "A",
                  "explanation": "Initial official answer key.",
                  "marks": "1.00",
                  "negative_marking": "0.33",
                  "subject": "Operating Systems",
                  "topic": "Virtual Memory & Paging"
                }
            ]
        }
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False, encoding='utf-8') as tf:
            json.dump(initial_q, tf)
            init_path = tf.name

        try:
            call_command('import_questions', init_path)
            q = Question.objects.get(question_text=initial_q['questions'][0]['question_text'])
            self.assertEqual(q.correct_answer, "A")

            # 2. Re-import with a conflicting revised answer "B" WITHOUT --update-answers
            revised_q = {
                "exam": "GATE-CSE",
                "year": 2023,
                "questions": [
                    {
                      "id": "PYQ-2023-DISC",
                      "question_text": "Which algorithm is non-preemptive among the following?",
                      "question_type": "MCQ",
                      "options": ["FCFS", "Round Robin", "SRTF", "Preemptive Priority"],
                      "correct_answer": "B",
                      "explanation": "Revised challenge key.",
                      "marks": "1.00",
                      "negative_marking": "0.33",
                      "subject": "Operating Systems",
                      "topic": "Virtual Memory & Paging"
                    }
                ]
            }
            with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False, encoding='utf-8') as tf2:
                json.dump(revised_q, tf2)
                revised_path = tf2.name

            try:
                # Should detect discrepancy and NOT silently overwrite
                call_command('import_questions', revised_path)
                q.refresh_from_db()
                self.assertEqual(q.correct_answer, "A")  # Preserved!

                # 3. Now re-import WITH --update-answers
                call_command('import_questions', revised_path, update_answers=True)
                q.refresh_from_db()
                self.assertEqual(q.correct_answer, "B")  # Updated cleanly!
                self.assertEqual(q.explanation, "Revised challenge key.")
            finally:
                if os.path.exists(revised_path):
                    os.remove(revised_path)
        finally:
            if os.path.exists(init_path):
                os.remove(init_path)

    def test_pyqs_in_mock_test_engine_security(self):
        """Verifies PYQ mock tests can be taken through the engine without leaking answers."""
        sample_pyq_data = {
            "exam": "GATE-CSE",
            "year": 2024,
            "paper_title": "GATE CSE 2024 Official Paper",
            "test_id": "GATE-CSE-2024",
            "questions": [
                {
                  "question_text": "Which layer does IP belong to in TCP/IP?",
                  "question_type": "MCQ",
                  "options": ["Data Link", "Network", "Transport", "Application"],
                  "correct_answer": "B",
                  "explanation": "IP is network layer.",
                  "marks": "1.00",
                  "negative_marking": "0.33",
                  "subject": "Computer Networks",
                  "topic": "Transport Layer"
                }
            ]
        }
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False, encoding='utf-8') as tf:
            json.dump(sample_pyq_data, tf)
            f_path = tf.name

        try:
            call_command('import_questions', f_path)

            # Start attempt on the PYQ test
            start_res = self.client.post('/api/tests/start/', data={"test_id": "GATE-CSE-2024"}, content_type='application/json')
            self.assertEqual(start_res.status_code, 201)
            attempt_data = start_res.json()
            attempt_id = attempt_data['attempt_id']

            # Answer and explanation must NOT be exposed
            q_payload = attempt_data['questions'][0]
            self.assertNotIn('correct_answer', q_payload)
            self.assertNotIn('explanation', q_payload)

            # Submit and verify result
            q_id = q_payload['id']
            self.client.post(
                f'/api/tests/attempts/{attempt_id}/response/',
                data={"question_id": q_id, "response_data": "B", "status": "ANSWERED"},
                content_type='application/json'
            )
            sub_res = self.client.post(f'/api/tests/attempts/{attempt_id}/submit/', data={}, content_type='application/json')
            self.assertEqual(sub_res.status_code, 200)

            # Result scorecard can now be safely retrieved
            res = self.client.get(f'/api/tests/attempts/{attempt_id}/result/')
            self.assertEqual(res.status_code, 200)
            self.assertEqual(Decimal(str(res.json()['summary']['marks_obtained'])), Decimal("1.00"))
        finally:
            if os.path.exists(f_path):
                os.remove(f_path)


class PracticeSystemTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.exam = Exam.objects.create(name="GATE Computer Science", code="GATE-CSE")
        self.sub_os = Subject.objects.create(exam=self.exam, name="Operating Systems", code="CS-OS", order=1)
        self.top_os_sync = Topic.objects.create(subject=self.sub_os, name="Synchronization", order=1)
        self.top_os_mem = Topic.objects.create(subject=self.sub_os, name="Memory Management", order=2)

        self.sub_dbms = Subject.objects.create(exam=self.exam, name="Databases", code="CS-DBMS", order=2)
        self.top_db_sql = Topic.objects.create(subject=self.sub_dbms, name="SQL & Relational Algebra", order=1)

        # Question 1: OS Sync Easy MCQ
        self.q1 = Question.objects.create(
            subject=self.sub_os,
            topic=self.top_os_sync,
            question_text="Peterson's solution is used for mutual exclusion between how many processes?",
            question_type=QuestionType.MCQ,
            options=["1", "2", "3", "Any number"],
            correct_answer="B",
            explanation="Peterson's algorithm is a classic concurrent programming algorithm for two processes.",
            difficulty=DifficultyLevel.EASY,
            marks=Decimal("1.00"),
            negative_marking=Decimal("0.33"),
        )

        # Question 2: OS Mem Medium MCQ
        self.q2 = Question.objects.create(
            subject=self.sub_os,
            topic=self.top_os_mem,
            question_text="Belady's anomaly occurs in which page replacement algorithm?",
            question_type=QuestionType.MCQ,
            options=["LRU", "Optimal", "FIFO", "Clock"],
            correct_answer="C",
            explanation="FIFO can experience more page faults when increasing page frames.",
            difficulty=DifficultyLevel.MEDIUM,
            marks=Decimal("2.00"),
            negative_marking=Decimal("0.66"),
        )

        # Question 3: OS Sync Hard MSQ
        self.q3 = Question.objects.create(
            subject=self.sub_os,
            topic=self.top_os_sync,
            question_text="Which of the following are necessary conditions for deadlock to occur?",
            question_type=QuestionType.MSQ,
            options=["Mutual Exclusion", "Hold and Wait", "No Preemption", "Circular Wait"],
            correct_answer=["A", "B", "C", "D"],
            explanation="Coffman conditions: Mutual Exclusion, Hold and Wait, No Preemption, Circular Wait.",
            difficulty=DifficultyLevel.HARD,
            marks=Decimal("2.00"),
            negative_marking=Decimal("0.00"),
        )

        # Question 4: DBMS SQL Medium NAT
        self.q4 = Question.objects.create(
            subject=self.sub_dbms,
            topic=self.top_db_sql,
            question_text="A relation R with 100 tuples is natural joined with an empty relation S. How many tuples are in the result?",
            question_type=QuestionType.NAT,
            options=[],
            correct_answer="0",
            explanation="Joining with an empty relation yields 0 tuples.",
            difficulty=DifficultyLevel.MEDIUM,
            marks=Decimal("1.00"),
            negative_marking=Decimal("0.00"),
        )

    def test_practice_preview_matching_counts_and_breakdown(self):
        # Preview OS subject
        res = self.client.get('/api/questions/practice/preview/', {
            'exam': 'GATE-CSE',
            'subject': self.sub_os.id,
            'count': 10
        })
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data['matching_count'], 3)
        self.assertEqual(data['requested_count'], 10)
        self.assertTrue(data['insufficient'])
        self.assertEqual(data['breakdown']['types']['MCQ'], 2)
        self.assertEqual(data['breakdown']['types']['MSQ'], 1)
        self.assertEqual(data['breakdown']['types']['NAT'], 0)
        self.assertEqual(data['breakdown']['difficulty']['EASY'], 1)
        self.assertEqual(data['breakdown']['difficulty']['MEDIUM'], 1)
        self.assertEqual(data['breakdown']['difficulty']['HARD'], 1)

        # Preview OS Sync topic
        res_topic = self.client.get('/api/questions/practice/preview/', {
            'exam': 'GATE-CSE',
            'subjects': str(self.sub_os.id),
            'topics': str(self.top_os_sync.id),
            'count': 2
        })
        self.assertEqual(res_topic.status_code, 200)
        self.assertEqual(res_topic.json()['matching_count'], 2)
        self.assertFalse(res_topic.json()['insufficient'])

    def test_start_subject_practice_session_no_answer_leakage(self):
        payload = {
            'exam': 'GATE-CSE',
            'session_type': 'Subject Practice',
            'subjects': [self.sub_os.id],
            'count': 5
        }
        res = self.client.post('/api/questions/practice/session/', data=payload, content_type='application/json')
        self.assertEqual(res.status_code, 201)
        data = res.json()

        self.assertIsNotNone(data['session_id'])
        self.assertEqual(len(data['questions']), 3)
        self.assertTrue(data['insufficient'])

        # Verify correct_answer and explanation are NOT leaked in practice questions payload
        for q in data['questions']:
            self.assertNotIn('correct_answer', q)
            self.assertNotIn('explanation', q)
            self.assertEqual(q['subject_name'], 'Operating Systems')

        # Verify PracticeSession record in database
        sess = PracticeSession.objects.get(id=data['session_id'])
        self.assertEqual(sess.session_type, 'Subject Practice')
        self.assertEqual(sess.total_questions, 3)
        self.assertEqual(sess.total_marks_available, Decimal("5.00"))

    def test_start_custom_practice_test_and_insufficient_handling(self):
        payload = {
            'exam': 'GATE-CSE',
            'session_type': 'Custom Practice',
            'subjects': [self.sub_os.id, self.sub_dbms.id],
            'difficulty': 'MEDIUM',
            'count': 15,
            'time_limit_mins': 30
        }
        res = self.client.post('/api/questions/practice/session/', data=payload, content_type='application/json')
        self.assertEqual(res.status_code, 201)
        data = res.json()

        # Both q2 (OS Medium) and q4 (DBMS Medium) match
        self.assertEqual(len(data['questions']), 2)
        self.assertTrue(data['insufficient'])
        self.assertEqual(data['difficulty'], 'MEDIUM')
        self.assertEqual(data['time_limit_mins'], 30)

    def test_exclude_ids_avoids_repeated_questions(self):
        # We have 3 OS questions. If we exclude q1 and request 2 questions, returned must be q2 and q3.
        payload = {
            'exam': 'GATE-CSE',
            'subjects': [self.sub_os.id],
            'count': 2,
            'exclude_ids': [self.q1.id]
        }
        res = self.client.post('/api/questions/practice/session/', data=payload, content_type='application/json')
        self.assertEqual(res.status_code, 201)
        returned_ids = [q['id'] for q in res.json()['questions']]
        self.assertNotIn(self.q1.id, returned_ids)
        self.assertIn(self.q2.id, returned_ids)
        self.assertIn(self.q3.id, returned_ids)

    def test_evaluate_practice_question_immediate_feedback(self):
        # Correct MCQ
        eval_res = self.client.post(
            f'/api/questions/{self.q1.id}/evaluate/',
            data={'response_data': 'B'},
            content_type='application/json'
        )
        self.assertEqual(eval_res.status_code, 200)
        data = eval_res.json()
        self.assertTrue(data['is_correct'])
        self.assertEqual(Decimal(data['marks_awarded']), Decimal("1.00"))
        self.assertEqual(Decimal(data['negative_applied']), Decimal("0.00"))
        self.assertEqual(data['correct_answer'], 'B')
        self.assertIn("Peterson's algorithm", data['explanation'])

        # Incorrect MCQ with negative marking
        eval_wrong = self.client.post(
            '/api/questions/practice/evaluate-question/',
            data={'question_id': self.q1.id, 'response_data': 'A'},
            content_type='application/json'
        )
        self.assertEqual(eval_wrong.status_code, 200)
        data_wrong = eval_wrong.json()
        self.assertFalse(data_wrong['is_correct'])
        self.assertEqual(Decimal(data_wrong['marks_awarded']), Decimal("0.00"))
        self.assertEqual(Decimal(data_wrong['negative_applied']), Decimal("0.33"))

    def test_evaluate_practice_question_msq_and_nat(self):
        # MSQ exact match
        msq_eval = self.client.post(
            f'/api/questions/{self.q3.id}/evaluate/',
            data={'response_data': ['B', 'A', 'D', 'C']},
            content_type='application/json'
        )
        self.assertEqual(msq_eval.status_code, 200)
        self.assertTrue(msq_eval.json()['is_correct'])
        self.assertEqual(Decimal(msq_eval.json()['marks_awarded']), Decimal("2.00"))

        # MSQ partial (receives 0 marks, no negative)
        msq_partial = self.client.post(
            f'/api/questions/{self.q3.id}/evaluate/',
            data={'response_data': ['A', 'B']},
            content_type='application/json'
        )
        self.assertEqual(msq_partial.status_code, 200)
        self.assertFalse(msq_partial.json()['is_correct'])
        self.assertEqual(Decimal(msq_partial.json()['marks_awarded']), Decimal("0.00"))
        self.assertEqual(Decimal(msq_partial.json()['negative_applied']), Decimal("0.00"))

        # NAT evaluation
        nat_eval = self.client.post(
            f'/api/questions/{self.q4.id}/evaluate/',
            data={'response_data': '0.0'},
            content_type='application/json'
        )
        self.assertEqual(nat_eval.status_code, 200)
        self.assertTrue(nat_eval.json()['is_correct'])
        self.assertEqual(Decimal(nat_eval.json()['marks_awarded']), Decimal("1.00"))

    def test_complete_practice_session_and_history_separation(self):
        # Create session
        start_res = self.client.post('/api/questions/practice/session/', data={
            'exam': 'GATE-CSE',
            'session_type': 'Custom Practice',
            'count': 3
        }, content_type='application/json')
        session_id = start_res.json()['session_id']

        # Complete session
        complete_payload = {
            'session_id': session_id,
            'time_spent_seconds': 145,
            'responses': [
                {'question_id': self.q1.id, 'response_data': 'B', 'status': 'ANSWERED'},  # Correct (+1.00)
                {'question_id': self.q2.id, 'response_data': 'A', 'status': 'ANSWERED'},  # Incorrect (-0.66)
                {'question_id': self.q4.id, 'response_data': None, 'status': 'NOT_ANSWERED'}  # Unanswered
            ]
        }
        comp_res = self.client.post('/api/questions/practice/complete/', data=complete_payload, content_type='application/json')
        self.assertEqual(comp_res.status_code, 200)
        data = comp_res.json()
        summary = data['summary']

        self.assertEqual(summary['total_questions'], 3)
        self.assertEqual(summary['attempted_count'], 2)
        self.assertEqual(summary['correct_count'], 1)
        self.assertEqual(summary['incorrect_count'], 1)
        self.assertEqual(summary['unanswered_count'], 1)
        self.assertEqual(Decimal(str(summary['marks_obtained'])), Decimal("0.34"))
        self.assertEqual(summary['accuracy_percentage'], '50.0')

        # Check practice history endpoint
        hist_res = self.client.get('/api/questions/practice/history/')
        self.assertEqual(hist_res.status_code, 200)
        hist_list = hist_res.json()
        self.assertEqual(len(hist_list), 1)
        self.assertEqual(hist_list[0]['id'], session_id)

        # Ensure formal test attempts endpoint has NO practice attempts
        formal_hist_res = self.client.get('/api/tests/attempts/history/?exam=GATE-CSE')
        self.assertEqual(formal_hist_res.status_code, 200)
        self.assertEqual(len(formal_hist_res.json()), 0)


class BookmarkAndHistoryAdvancedTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.exam = Exam.objects.create(name="GATE Computer Science", code="GATE-CSE")
        self.sub_os = Subject.objects.create(exam=self.exam, name="Operating Systems", code="CS-OS", order=1)
        self.top_os_sync = Topic.objects.create(subject=self.sub_os, name="Synchronization", order=1)
        self.top_os_mem = Topic.objects.create(subject=self.sub_os, name="Memory Management", order=2)

        self.sub_algo = Subject.objects.create(exam=self.exam, name="Algorithms", code="CS-ALGO", order=2)
        self.top_algo_graph = Topic.objects.create(subject=self.sub_algo, name="Graph Theory", order=1)

        # Question 1: OS Sync
        self.q1 = Question.objects.create(
            subject=self.sub_os,
            topic=self.top_os_sync,
            question_text="What is the critical section problem?",
            question_type=QuestionType.MCQ,
            options=["A", "B", "C", "D"],
            correct_answer="A",
            explanation="Critical section is code where shared resources are accessed.",
            difficulty=DifficultyLevel.EASY,
            marks=Decimal("1.00"),
            negative_marking=Decimal("0.33"),
        )

        # Question 2: OS Mem Hard
        self.q2 = Question.objects.create(
            subject=self.sub_os,
            topic=self.top_os_mem,
            question_text="Explain TLB reach calculation.",
            question_type=QuestionType.NAT,
            options=[],
            correct_answer="1024",
            explanation="TLB reach = TLB Size * Page Size.",
            difficulty=DifficultyLevel.HARD,
            marks=Decimal("2.00"),
            negative_marking=Decimal("0.00"),
        )

        # Question 3: Algo Graph
        self.q3 = Question.objects.create(
            subject=self.sub_algo,
            topic=self.top_algo_graph,
            question_text="Which algorithm finds MST in O(E log V)?",
            question_type=QuestionType.MCQ,
            options=["Prim", "Kruskal", "Dijkstra", "Bellman-Ford"],
            correct_answer="B",
            explanation="Kruskal's algorithm with union-find runs in O(E log V).",
            difficulty=DifficultyLevel.MEDIUM,
            marks=Decimal("2.00"),
            negative_marking=Decimal("0.66"),
        )

    def test_bookmark_creation_and_duplicate_prevention(self):
        # 1. Create Bookmark via POST /api/questions/bookmarks/
        res = self.client.post('/api/questions/bookmarks/', data={'question_id': self.q1.id}, content_type='application/json')
        self.assertEqual(res.status_code, 201)
        self.assertEqual(res.json()['question_id'], self.q1.id)
        self.assertEqual(Bookmark.objects.count(), 1)

        # 2. Attempt duplicate bookmark - must NOT create duplicate row
        dup_res = self.client.post('/api/questions/bookmarks/', data={'question_id': self.q1.id}, content_type='application/json')
        self.assertEqual(dup_res.status_code, 200)
        self.assertEqual(Bookmark.objects.count(), 1)

    def test_bookmark_toggle_and_deletion(self):
        # 1. Toggle ON
        res1 = self.client.post(f'/api/questions/{self.q2.id}/bookmark/')
        self.assertEqual(res1.status_code, 201)
        self.assertTrue(res1.json()['bookmarked'])
        self.assertEqual(Bookmark.objects.filter(question=self.q2).count(), 1)

        # 2. Toggle OFF
        res2 = self.client.post(f'/api/questions/{self.q2.id}/bookmark/')
        self.assertEqual(res2.status_code, 200)
        self.assertFalse(res2.json()['bookmarked'])
        self.assertEqual(Bookmark.objects.filter(question=self.q2).count(), 0)

        # 3. Create and delete by bookmark ID
        bm = Bookmark.objects.create(question=self.q3)
        del_res = self.client.delete(f'/api/questions/bookmarks/{bm.id}/')
        self.assertEqual(del_res.status_code, 200)
        self.assertEqual(Bookmark.objects.filter(id=bm.id).count(), 0)

    def test_bookmarked_question_ids_lookup(self):
        Bookmark.objects.create(question=self.q1)
        Bookmark.objects.create(question=self.q3)

        res = self.client.get('/api/questions/bookmarks/ids/')
        self.assertEqual(res.status_code, 200)
        ids = res.json()['bookmarked_ids']
        self.assertIn(self.q1.id, ids)
        self.assertIn(self.q3.id, ids)
        self.assertNotIn(self.q2.id, ids)

    def test_bookmark_filtering(self):
        Bookmark.objects.create(question=self.q1)  # OS, Easy, MCQ
        Bookmark.objects.create(question=self.q2)  # OS, Hard, NAT
        Bookmark.objects.create(question=self.q3)  # Algo, Medium, MCQ

        # Filter by Subject
        res_sub = self.client.get('/api/questions/bookmarks/', {'subject': self.sub_os.id})
        self.assertEqual(res_sub.status_code, 200)
        self.assertEqual(len(res_sub.json()), 2)

        # Filter by Difficulty
        res_diff = self.client.get('/api/questions/bookmarks/', {'difficulty': 'HARD'})
        self.assertEqual(res_diff.status_code, 200)
        self.assertEqual(len(res_diff.json()), 1)
        self.assertEqual(res_diff.json()[0]['question_id'], self.q2.id)

        # Filter by Question Type
        res_type = self.client.get('/api/questions/bookmarks/', {'question_type': 'MCQ'})
        self.assertEqual(res_type.status_code, 200)
        self.assertEqual(len(res_type.json()), 2)

    def test_start_bookmark_practice_drill(self):
        b1 = Bookmark.objects.create(question=self.q1)
        b2 = Bookmark.objects.create(question=self.q2)

        payload = {
            'exam': 'GATE-CSE',
            'bookmark_ids': [b1.id, b2.id],
            'count': 10
        }
        res = self.client.post('/api/questions/bookmarks/practice/', data=payload, content_type='application/json')
        self.assertEqual(res.status_code, 201)
        data = res.json()

        self.assertEqual(data['session_type'], 'Bookmark Practice')
        self.assertEqual(len(data['questions']), 2)
        # Verify correct answers are NOT exposed
        for q in data['questions']:
            self.assertNotIn('correct_answer', q)
            self.assertNotIn('explanation', q)

        # Verify PracticeSession record in SQLite
        sess = PracticeSession.objects.get(id=data['session_id'])
        self.assertEqual(sess.session_type, 'Bookmark Practice')
        self.assertEqual(sess.total_questions, 2)

    def test_attempt_history_filtering_and_practice_merging(self):
        from apps.tests.models import MockTest, TestAttempt, AttemptStatus, TestType

        # Create Mock Test and Attempt
        mock_test = MockTest.objects.create(
            exam=self.exam,
            test_id="GATE-FLT-TEST",
            title="GATE CSE Full Mock 1",
            test_type=TestType.FULL_LENGTH,
            duration_mins=180,
            total_questions=65
        )
        attempt = TestAttempt.objects.create(
            test=mock_test,
            exam=self.exam,
            status=AttemptStatus.SUBMITTED,
            duration_mins=180,
            total_marks_available=Decimal("100.00"),
            marks_obtained=Decimal("65.50"),
            total_questions=65,
            attempted_count=50,
            correct_count=40,
            incorrect_count=10,
            unanswered_count=15,
            accuracy_percentage=Decimal("80.00")
        )

        # Create a PracticeSession
        p_sess = PracticeSession.objects.create(
            exam=self.exam,
            title="OS Quick Practice",
            session_type="Subject Practice",
            total_questions=5,
            total_marks_available=Decimal("10.00"),
            marks_obtained=Decimal("8.00"),
            accuracy_percentage=Decimal("80.00"),
            session_data={'evaluated_questions': [{'question_id': self.q1.id, 'user_response': 'A'}]}
        )

        # 1. Standard history query - only mock tests
        std_res = self.client.get('/api/tests/attempts/history/?exam=GATE-CSE')
        self.assertEqual(std_res.status_code, 200)
        self.assertEqual(len(std_res.json()), 1)
        self.assertEqual(std_res.json()[0]['test_id'], 'GATE-FLT-TEST')
        self.assertEqual(std_res.json()[0]['test_type'], 'Full-Length')

        # 2. Filter test_type=Practice - returns practice sessions
        prac_res = self.client.get('/api/tests/attempts/history/?exam=GATE-CSE&test_type=Practice')
        self.assertEqual(prac_res.status_code, 200)
        self.assertEqual(len(prac_res.json()), 1)
        self.assertEqual(prac_res.json()[0]['test_title'], 'OS Quick Practice')
        self.assertEqual(prac_res.json()[0]['record_type'], 'practice')

        # 3. Include practice = true - merges both
        all_res = self.client.get('/api/tests/attempts/history/?exam=GATE-CSE&include_practice=true')
        self.assertEqual(all_res.status_code, 200)
        self.assertEqual(len(all_res.json()), 2)

        # 4. Access previous practice session result review
        res_review = self.client.get(f'/api/questions/practice/session/{p_sess.id}/result/')
        self.assertEqual(res_review.status_code, 200)
        review_data = res_review.json()
        self.assertEqual(review_data['title'], 'OS Quick Practice')
        self.assertEqual(len(review_data['questions']), 1)


class Gate2025PYQIntegrationTests(TestCase):
    """
    Verification tests for GATE CSE 2025 Previous Year Questions (PYQ)
    extracted, verified against official answer key, imported, and made
    eligible for mock tests and practice engines.
    """
    def setUp(self):
        self.client = Client()
        self.json_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
            'data', 'pyq', 'gate_cse_2025.json'
        )

    def test_gate_2025_import_command_and_verification(self):
        # 1. Run import command
        self.assertTrue(os.path.exists(self.json_path), f"JSON file missing: {self.json_path}")
        call_command('import_questions', self.json_path, '--year', '2025')

        # 2. Verify all 65 questions were imported
        exam = Exam.objects.filter(code='GATE-CSE').first()
        self.assertIsNotNone(exam)
        from apps.tests.models import MockTest, TestAttempt, AttemptStatus
        mock_test = MockTest.objects.filter(test_id='GATE-CSE-2025').first()
        self.assertIsNotNone(mock_test)
        self.assertEqual(mock_test.questions.count(), 65)
        self.assertEqual(mock_test.total_questions, 65)
        self.assertEqual(mock_test.total_marks, Decimal('100.00'))

        # 3. Verify duplicate prevention on re-import
        call_command('import_questions', self.json_path, '--year', '2025')
        self.assertEqual(mock_test.questions.count(), 65)

        # 4. Verify question types and distribution
        mcq_count = mock_test.questions.filter(question_type=QuestionType.MCQ).count()
        msq_count = mock_test.questions.filter(question_type=QuestionType.MSQ).count()
        nat_count = mock_test.questions.filter(question_type=QuestionType.NAT).count()
        self.assertEqual(mcq_count, 30)
        self.assertEqual(msq_count, 13)
        self.assertEqual(nat_count, 22)
        self.assertEqual(mcq_count + msq_count + nat_count, 65)

        # 5. Verify year API returns 2025
        year_res = self.client.get('/api/questions/years/?exam=GATE-CSE')
        self.assertEqual(year_res.status_code, 200)
        years_data = {item['year']: item['question_count'] for item in year_res.json()['years']}
        self.assertIn(2025, years_data)
        self.assertEqual(years_data[2025], 65)

        # 6. Verify year-wise question filter API
        q_year_res = self.client.get('/api/questions/?year=2025')
        self.assertEqual(q_year_res.status_code, 200)
        self.assertEqual(q_year_res.json()['count'], 65)

        # 7. Verify mock test launch for GATE-CSE-2025
        start_res = self.client.post(
            '/api/tests/start/',
            data=json.dumps({'test_id': 'GATE-CSE-2025', 'exam_code': 'GATE-CSE'}),
            content_type='application/json'
        )
        self.assertEqual(start_res.status_code, 201)
        attempt_data = start_res.json()
        self.assertEqual(len(attempt_data['questions']), 65)

        # Ensure no duplicates in loaded test questions
        loaded_q_ids = [q['id'] for q in attempt_data['questions']]
        self.assertEqual(len(loaded_q_ids), len(set(loaded_q_ids)))

        # 8. Verify practice preview includes 2025 questions
        preview_res = self.client.get('/api/questions/practice/preview/?exam=GATE-CSE')
        self.assertEqual(preview_res.status_code, 200)
        self.assertGreaterEqual(preview_res.json()['matching_count'], 65)

    def test_gate_2025_cs2_import_and_selection_pool(self):
        cs2_json_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
            'data', 'pyq', 'gate_cse_2025_cs2.json'
        )
        self.assertTrue(os.path.exists(cs2_json_path))

        # Import CS2 questions without creating a dedicated mock test
        call_command('import_questions', cs2_json_path, '--no-mock-test')

        exam = Exam.objects.filter(code='GATE-CSE').first()
        from apps.tests.models import MockTest

        # Verify no separate mock test was created for CS2
        self.assertIsNone(MockTest.objects.filter(test_id='GATE-CSE-2025-CS2').first())

        # Verify question types and distribution for CS2
        cs2_qs = Question.objects.filter(
            subject__exam=exam,
            question_text__icontains='walk → jog → sprint'
        )
        self.assertEqual(cs2_qs.count(), 1)

        # Verify duplicate prevention on re-import
        call_command('import_questions', cs2_json_path, '--no-mock-test')

        # Verify eligibility in question selection for Full-Length Mock Tests
        start_res = self.client.post(
            '/api/tests/start/',
            data=json.dumps({
                'test_id': 'GATE-FLT-TEST-CS2-POOL',
                'exam_code': 'GATE-CSE',
                'total_questions': 65,
                'test_type': 'Full-Length'
            }),
            content_type='application/json'
        )
        self.assertEqual(start_res.status_code, 201)
        data = start_res.json()
        self.assertEqual(len(data['questions']), 65)
        # Verify no duplicate questions within attempt
        loaded_ids = [q['id'] for q in data['questions']]
        self.assertEqual(len(loaded_ids), len(set(loaded_ids)))

        # Clean up test mock test
        MockTest.objects.filter(test_id='GATE-FLT-TEST-CS2-POOL').delete()

    def test_gate_2024_cs1_import_and_selection_pool(self):
        cs1_2024_json = os.path.join(
            os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
            'data', 'pyq', 'gate_cse_2024_cs1.json'
        )
        self.assertTrue(os.path.exists(cs1_2024_json))

        # Import 2024 CS1 questions without creating dedicated mock test
        call_command('import_questions', cs1_2024_json, '--no-mock-test')

        exam = Exam.objects.filter(code='GATE-CSE').first()
        from apps.tests.models import MockTest

        # Verify no dedicated mock test was created
        self.assertIsNone(MockTest.objects.filter(test_id='GATE-CSE-2024-CS1').first())

        # Verify question types and distribution for 2024 CS1
        q_count = Question.objects.filter(
            subject__exam=exam,
            question_text__icontains='dry → arid → parched'
        ).count()
        self.assertEqual(q_count, 1)

        # Verify duplicate prevention on re-import
        call_command('import_questions', cs1_2024_json, '--no-mock-test')

        # Verify eligibility in question selection for Full-Length Mock Tests
        start_res = self.client.post(
            '/api/tests/start/',
            data=json.dumps({
                'test_id': 'GATE-FLT-TEST-2024-POOL',
                'exam_code': 'GATE-CSE',
                'total_questions': 65,
                'test_type': 'Full-Length'
            }),
            content_type='application/json'
        )
        self.assertEqual(start_res.status_code, 201)
        data = start_res.json()
        self.assertEqual(len(data['questions']), 65)

        # Verify no duplicate questions within attempt
        loaded_ids = [q['id'] for q in data['questions']]
        self.assertEqual(len(loaded_ids), len(set(loaded_ids)))

        # Clean up test mock test
        MockTest.objects.filter(test_id='GATE-FLT-TEST-2024-POOL').delete()




