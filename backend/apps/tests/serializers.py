from decimal import Decimal
from rest_framework import serializers
from apps.questions.models import Question
from .models import MockTest, TestAttempt, TestResponse, ResponseStatus


class MockTestSerializer(serializers.ModelSerializer):
    exam_code = serializers.ReadOnlyField(source='exam.code')
    total_questions = serializers.SerializerMethodField()

    class Meta:
        model = MockTest
        fields = [
            'id',
            'test_id',
            'title',
            'exam',
            'exam_code',
            'test_type',
            'duration_mins',
            'total_questions',
            'total_marks',
            'difficulty',
            'overview',
            'marking_scheme',
            'instructions',
            'is_active',
        ]

    def get_total_questions(self, obj):
        count = obj.questions.count()
        if count > 0:
            return count
        available = Question.objects.filter(subject__exam=obj.exam, is_active=True).count()
        return min(obj.total_questions, available) if available > 0 else obj.total_questions


class CandidateQuestionSerializer(serializers.ModelSerializer):
    """
    Exposes only question content needed during the active test.
    Never exposes correct_answer or explanation to candidates while taking the test.
    """
    subject_name = serializers.ReadOnlyField(source='subject.name')
    topic_name = serializers.ReadOnlyField(source='topic.name')
    set_id = serializers.ReadOnlyField(source='question_set.id')
    set_title = serializers.ReadOnlyField(source='question_set.title')
    set_content = serializers.ReadOnlyField(source='question_set.content')
    set_type = serializers.ReadOnlyField(source='question_set.set_type')

    class Meta:
        model = Question
        fields = [
            'id',
            'question_text',
            'question_type',
            'options',
            'marks',
            'negative_marking',
            'subject_name',
            'topic_name',
            'set_id',
            'set_title',
            'set_content',
            'set_type',
        ]


class TestResponseSerializer(serializers.ModelSerializer):
    question_id = serializers.ReadOnlyField(source='question.id')

    class Meta:
        model = TestResponse
        fields = [
            'question_id',
            'question_order',
            'response_data',
            'status',
            'updated_at',
        ]


class TestAttemptSerializer(serializers.ModelSerializer):
    test_id = serializers.ReadOnlyField(source='test.test_id')
    test_title = serializers.ReadOnlyField(source='test.title')
    exam_code = serializers.ReadOnlyField(source='exam.code')
    responses = TestResponseSerializer(many=True, read_only=True)

    class Meta:
        model = TestAttempt
        fields = [
            'id',
            'test_id',
            'test_title',
            'exam_code',
            'status',
            'duration_mins',
            'time_remaining_seconds',
            'started_at',
            'completed_at',
            'responses',
            'total_marks_available',
            'marks_obtained',
            'total_questions',
            'correct_count',
            'incorrect_count',
            'unanswered_count',
            'attempted_count',
            'accuracy_percentage',
            'is_evaluated',
            'evaluated_at',
        ]


class EvaluatedResponseDetailSerializer(serializers.ModelSerializer):
    """
    Exposes evaluated question response details post-submission,
    including candidate response, correct answer, explanation, and marks.
    """
    question_id = serializers.ReadOnlyField(source='question.id')
    question_type = serializers.ReadOnlyField(source='question.question_type')
    question_text = serializers.ReadOnlyField(source='question.question_text')
    options = serializers.ReadOnlyField(source='question.options')
    subject_name = serializers.ReadOnlyField(source='question.subject.name')
    topic_name = serializers.ReadOnlyField(source='question.topic.name')
    set_id = serializers.ReadOnlyField(source='question.question_set.id')
    set_title = serializers.ReadOnlyField(source='question.question_set.title')
    set_content = serializers.ReadOnlyField(source='question.question_set.content')
    set_type = serializers.ReadOnlyField(source='question.question_set.set_type')
    marks_available = serializers.ReadOnlyField(source='question.marks')
    negative_marking = serializers.ReadOnlyField(source='question.negative_marking')
    candidate_answer = serializers.ReadOnlyField(source='response_data')
    correct_answer = serializers.ReadOnlyField(source='question.correct_answer')
    explanation = serializers.ReadOnlyField(source='question.explanation')
    is_attempted = serializers.SerializerMethodField()
    final_score = serializers.SerializerMethodField()

    class Meta:
        model = TestResponse
        fields = [
            'question_id',
            'question_order',
            'question_type',
            'question_text',
            'options',
            'subject_name',
            'topic_name',
            'marks_available',
            'negative_marking',
            'set_id',
            'set_title',
            'set_content',
            'set_type',
            'candidate_answer',
            'correct_answer',
            'explanation',
            'status',
            'is_attempted',
            'is_correct',
            'marks_obtained',
            'negative_marks_applied',
            'final_score',
        ]

    def get_is_attempted(self, obj):
        return obj.is_correct is not None

    def get_final_score(self, obj):
        return obj.marks_obtained - obj.negative_marks_applied


class TestResultSerializer(serializers.ModelSerializer):
    """
    Comprehensive test result serializer with summary metrics, time analysis,
    subject-wise breakdown, and question-level review.
    """
    attempt_id = serializers.ReadOnlyField(source='id')
    test = MockTestSerializer(read_only=True)
    summary = serializers.SerializerMethodField()
    time_analysis = serializers.SerializerMethodField()
    subject_analysis = serializers.SerializerMethodField()
    questions = EvaluatedResponseDetailSerializer(source='responses', many=True, read_only=True)

    class Meta:
        model = TestAttempt
        fields = [
            'attempt_id',
            'test',
            'status',
            'started_at',
            'completed_at',
            'evaluated_at',
            'summary',
            'time_analysis',
            'subject_analysis',
            'questions',
        ]

    def get_summary(self, obj):
        return {
            'total_questions': obj.total_questions,
            'total_marks_available': obj.total_marks_available,
            'marks_obtained': obj.marks_obtained,
            'correct_count': obj.correct_count,
            'incorrect_count': obj.incorrect_count,
            'unanswered_count': obj.unanswered_count,
            'attempted_count': obj.attempted_count,
            'accuracy_percentage': obj.accuracy_percentage,
        }

    def get_time_analysis(self, obj):
        total_allowed = obj.duration_mins * 60
        remaining = max(0, obj.time_remaining_seconds)
        time_spent = max(0, total_allowed - remaining)
        avg_time = round(time_spent / obj.attempted_count, 1) if obj.attempted_count > 0 else 0.0

        return {
            'duration_seconds': total_allowed,
            'time_remaining_seconds': remaining,
            'total_time_spent_seconds': time_spent,
            'avg_time_per_attempted_seconds': avg_time,
        }

    def get_subject_analysis(self, obj):
        subjects_map = {}
        responses = obj.responses.select_related('question__subject')

        for r in responses:
            sub = r.question.subject
            sub_name = sub.name if sub else "General"
            sub_code = sub.code if sub else "GEN"

            if sub_name not in subjects_map:
                subjects_map[sub_name] = {
                    'subject_name': sub_name,
                    'subject_code': sub_code,
                    'total_questions': 0,
                    'total_marks_available': Decimal('0.00'),
                    'attempted_count': 0,
                    'unanswered_count': 0,
                    'correct_count': 0,
                    'incorrect_count': 0,
                    'marks_obtained': Decimal('0.00'),
                }

            entry = subjects_map[sub_name]
            entry['total_questions'] += 1
            entry['total_marks_available'] += r.question.marks

            if r.is_correct is not None:
                entry['attempted_count'] += 1
                if r.is_correct:
                    entry['correct_count'] += 1
                    entry['marks_obtained'] += r.marks_obtained
                else:
                    entry['incorrect_count'] += 1
                    entry['marks_obtained'] -= r.negative_marks_applied
            else:
                entry['unanswered_count'] += 1

        result_list = []
        for s_name, data in subjects_map.items():
            att = data['attempted_count']
            corr = data['correct_count']
            acc = round((corr / att) * 100, 2) if att > 0 else 0.0
            is_weak = bool(att > 0 and acc < 50.0)

            result_list.append({
                'subject_name': data['subject_name'],
                'subject_code': data['subject_code'],
                'total_questions': data['total_questions'],
                'total_marks_available': data['total_marks_available'],
                'attempted_count': data['attempted_count'],
                'unanswered_count': data['unanswered_count'],
                'correct_count': data['correct_count'],
                'incorrect_count': data['incorrect_count'],
                'marks_obtained': data['marks_obtained'],
                'accuracy_percentage': Decimal(str(acc)),
                'is_weak': is_weak,
            })

        result_list.sort(key=lambda x: x['subject_name'])
        return result_list


class TestAttemptHistorySerializer(serializers.ModelSerializer):
    """
    Summary serializer for completed attempt history.
    """
    test_id = serializers.ReadOnlyField(source='test.test_id')
    test_title = serializers.ReadOnlyField(source='test.title')
    test_type = serializers.ReadOnlyField(source='test.test_type')
    exam_code = serializers.ReadOnlyField(source='exam.code')
    exam_name = serializers.ReadOnlyField(source='exam.name')
    record_type = serializers.SerializerMethodField()

    def get_record_type(self, obj):
        return 'mock_test'

    class Meta:
        model = TestAttempt
        fields = [
            'id',
            'test_id',
            'test_title',
            'test_type',
            'record_type',
            'exam_code',
            'exam_name',
            'status',
            'started_at',
            'completed_at',
            'duration_mins',
            'time_remaining_seconds',
            'total_marks_available',
            'marks_obtained',
            'total_questions',
            'correct_count',
            'incorrect_count',
            'unanswered_count',
            'attempted_count',
            'accuracy_percentage',
        ]



