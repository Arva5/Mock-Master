from django.test import TestCase, Client
from django.core.exceptions import ValidationError
from django.db import IntegrityError
from django.contrib.auth import get_user_model
from .models import Exam, Subject, Topic


class ExamModelTests(TestCase):
    def test_exam_creation_and_str(self):
        exam = Exam.objects.create(
            name="Graduate Aptitude Test in Engineering - CSE",
            code="gate-cse",
            description="Official GATE CSE examination."
        )
        self.assertEqual(exam.code, "GATE-CSE")
        self.assertEqual(str(exam), "Graduate Aptitude Test in Engineering - CSE (GATE-CSE)")
        self.assertTrue(exam.is_active)
        self.assertEqual(exam.total_subjects, 0)

    def test_exam_empty_name_or_code_raises_validation_error(self):
        with self.assertRaises(ValidationError):
            Exam.objects.create(name="", code="GATE-CSE")

        with self.assertRaises(ValidationError):
            Exam.objects.create(name="GATE CSE", code="")

    def test_exam_unique_code_and_name(self):
        Exam.objects.create(name="GATE Computer Science", code="GATE-CS")
        with self.assertRaises(ValidationError):
            Exam.objects.create(name="GATE Computer Science", code="GATE-CS2")
        with self.assertRaises(ValidationError):
            Exam.objects.create(name="GATE CS Alternate", code="GATE-CS")


class SubjectModelTests(TestCase):
    def setUp(self):
        self.exam = Exam.objects.create(name="GATE CSE", code="GATE-CSE")
        self.other_exam = Exam.objects.create(name="CAT", code="CAT")

    def test_subject_creation_and_str(self):
        subject = Subject.objects.create(
            exam=self.exam,
            name="Operating Systems",
            code="CS-02",
            order=2
        )
        self.assertEqual(str(subject), "Operating Systems (GATE-CSE)")
        self.assertEqual(subject.total_topics, 0)
        self.assertEqual(subject.total_questions, 0)
        self.assertEqual(self.exam.total_subjects, 1)

    def test_subject_unique_per_exam(self):
        Subject.objects.create(exam=self.exam, name="Operating Systems")
        with self.assertRaises((ValidationError, IntegrityError)):
            Subject.objects.create(exam=self.exam, name="Operating Systems")

        other_subject = Subject.objects.create(exam=self.other_exam, name="Operating Systems")
        self.assertEqual(other_subject.exam.code, "CAT")


class TopicModelTests(TestCase):
    def setUp(self):
        self.exam = Exam.objects.create(name="GATE CSE", code="GATE-CSE")
        self.subject = Subject.objects.create(exam=self.exam, name="Operating Systems", code="CS-02")
        self.other_subject = Subject.objects.create(exam=self.exam, name="DBMS", code="CS-03")

    def test_topic_creation_and_str(self):
        topic = Topic.objects.create(
            subject=self.subject,
            name="Virtual Memory",
            order=1
        )
        self.assertEqual(str(topic), "Virtual Memory (Operating Systems)")
        self.assertEqual(topic.total_questions, 0)
        self.assertEqual(self.subject.total_topics, 1)

    def test_topic_unique_per_subject(self):
        Topic.objects.create(subject=self.subject, name="Virtual Memory")
        with self.assertRaises((ValidationError, IntegrityError)):
            Topic.objects.create(subject=self.subject, name="Virtual Memory")

        other_topic = Topic.objects.create(subject=self.other_subject, name="Virtual Memory")
        self.assertEqual(other_topic.subject.name, "DBMS")


class ExamAdminTests(TestCase):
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
        self.subject = Subject.objects.create(exam=self.exam, name="Operating Systems")
        self.topic = Topic.objects.create(subject=self.subject, name="Virtual Memory")

    def test_admin_changelist_views(self):
        response_exam = self.client.get('/admin/exams/exam/')
        self.assertEqual(response_exam.status_code, 200)

        response_subject = self.client.get('/admin/exams/subject/')
        self.assertEqual(response_subject.status_code, 200)

        response_topic = self.client.get('/admin/exams/topic/')
        self.assertEqual(response_topic.status_code, 200)


class ExamSerializerTests(TestCase):
    def test_exam_subject_topic_serialization(self):
        from .serializers import ExamSerializer
        exam = Exam.objects.create(name="GATE CSE", code="GATE-CSE")
        subject = Subject.objects.create(exam=exam, name="Algorithms", code="CS-01")
        topic = Topic.objects.create(subject=subject, name="Dynamic Programming")

        serializer = ExamSerializer(exam)
        data = serializer.data
        self.assertEqual(data['code'], 'GATE-CSE')
        self.assertEqual(len(data['subjects']), 1)
        self.assertEqual(data['subjects'][0]['name'], 'Algorithms')
        self.assertEqual(len(data['subjects'][0]['topics']), 1)
        self.assertEqual(data['subjects'][0]['topics'][0]['name'], 'Dynamic Programming')


class SeedGateSyllabusCommandTests(TestCase):
    def test_seed_command_creates_complete_syllabus_and_is_idempotent(self):
        from django.core.management import call_command
        call_command('seed_gate_syllabus')

        exam = Exam.objects.get(code='GATE-CSE')
        self.assertGreaterEqual(exam.subjects.count(), 12)

        os_sub = exam.subjects.get(name='Operating Systems')
        self.assertTrue(os_sub.topics.filter(name='CPU Scheduling').exists())
        self.assertTrue(os_sub.topics.filter(name='Virtual Memory & Paging').exists())
        self.assertGreater(os_sub.order, 0)

        algo_sub = exam.subjects.get(name='Algorithms')
        self.assertTrue(algo_sub.topics.filter(name='Dynamic Programming').exists())

        subject_count_before = Subject.objects.count()
        topic_count_before = Topic.objects.count()

        # Second execution: must be idempotent
        call_command('seed_gate_syllabus')

        self.assertEqual(Subject.objects.count(), subject_count_before)
        self.assertEqual(Topic.objects.count(), topic_count_before)


class ExamAPITests(TestCase):
    def setUp(self):
        self.client = Client()
        self.gate_exam = Exam.objects.create(
            name="Graduate Aptitude Test in Engineering - CSE",
            code="GATE-CSE"
        )
        self.cat_exam = Exam.objects.create(
            name="Common Admission Test",
            code="CAT"
        )
        self.inactive_exam = Exam.objects.create(
            name="Archived Exam",
            code="ARCHIVED",
            is_active=False
        )

        self.os_subject = Subject.objects.create(
            exam=self.gate_exam,
            name="Operating Systems",
            code="CS-02",
            order=2
        )
        self.algo_subject = Subject.objects.create(
            exam=self.gate_exam,
            name="Algorithms",
            code="CS-01",
            order=1
        )
        self.qa_subject = Subject.objects.create(
            exam=self.cat_exam,
            name="Quantitative Aptitude",
            code="QA"
        )

        self.vm_topic = Topic.objects.create(
            subject=self.os_subject,
            name="Virtual Memory",
            order=1
        )
        self.sched_topic = Topic.objects.create(
            subject=self.os_subject,
            name="CPU Scheduling",
            order=2
        )

    def test_list_exams(self):
        response = self.client.get('/api/exams/')
        self.assertEqual(response.status_code, 200)
        data = response.json()
        codes = [item['code'] for item in data]
        self.assertIn("GATE-CSE", codes)
        self.assertIn("CAT", codes)
        # Inactive exams should be excluded by default
        self.assertNotIn("ARCHIVED", codes)

    def test_list_subjects_by_exam_code_and_id(self):
        # By exam code
        response_code = self.client.get('/api/exams/GATE-CSE/subjects/')
        self.assertEqual(response_code.status_code, 200)
        data_code = response_code.json()
        subject_names = [s['name'] for s in data_code]
        self.assertIn("Algorithms", subject_names)
        self.assertIn("Operating Systems", subject_names)
        self.assertNotIn("Quantitative Aptitude", subject_names)

        # By exam ID
        response_id = self.client.get(f'/api/exams/{self.gate_exam.id}/subjects/')
        self.assertEqual(response_id.status_code, 200)

        # Query param filter on /api/subjects/
        response_filter = self.client.get('/api/subjects/?exam=GATE-CSE')
        self.assertEqual(response_filter.status_code, 200)
        self.assertEqual(len(response_filter.json()), 2)

    def test_list_subjects_404_for_nonexistent_exam(self):
        response = self.client.get('/api/exams/NONEXISTENT/subjects/')
        self.assertEqual(response.status_code, 404)

    def test_list_topics_by_subject(self):
        # Nested URL
        response_nested = self.client.get(f'/api/subjects/{self.os_subject.id}/topics/')
        self.assertEqual(response_nested.status_code, 200)
        topics = [t['name'] for t in response_nested.json()]
        self.assertIn("Virtual Memory", topics)
        self.assertIn("CPU Scheduling", topics)

        # Query param on /api/topics/
        response_query = self.client.get(f'/api/topics/?subject={self.os_subject.id}')
        self.assertEqual(response_query.status_code, 200)
        self.assertEqual(len(response_query.json()), 2)

    def test_list_topics_404_for_nonexistent_subject(self):
        response = self.client.get('/api/subjects/999999/topics/')
        self.assertEqual(response.status_code, 404)
