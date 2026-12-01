from rest_framework import serializers
from .models import Question, QuestionSet, PracticeSession, Bookmark


class QuestionSetSerializer(serializers.ModelSerializer):
    subject_name = serializers.ReadOnlyField(source='subject.name')
    exam_code = serializers.ReadOnlyField(source='subject.exam.code')
    question_count = serializers.IntegerField(source='questions.count', read_only=True)

    class Meta:
        model = QuestionSet
        fields = [
            'id',
            'subject',
            'subject_name',
            'exam_code',
            'title',
            'content',
            'set_type',
            'year',
            'slot',
            'source',
            'verification_status',
            'question_count',
            'created_at',
            'updated_at',
        ]


class QuestionSerializer(serializers.ModelSerializer):
    subject_name = serializers.ReadOnlyField(source='subject.name')
    topic_name = serializers.ReadOnlyField(source='topic.name')
    exam_code = serializers.ReadOnlyField(source='subject.exam.code')
    set_id = serializers.ReadOnlyField(source='question_set.id')
    set_title = serializers.ReadOnlyField(source='question_set.title')
    set_content = serializers.ReadOnlyField(source='question_set.content')
    set_type = serializers.ReadOnlyField(source='question_set.set_type')

    class Meta:
        model = Question
        fields = [
            'id',
            'subject',
            'subject_name',
            'topic',
            'topic_name',
            'exam_code',
            'question_set',
            'set_id',
            'set_title',
            'set_content',
            'set_type',
            'set_order',
            'year',
            'slot',
            'source',
            'verification_status',
            'question_text',
            'question_type',
            'options',
            'correct_answer',
            'explanation',
            'difficulty',
            'marks',
            'negative_marking',
            'is_active',
            'created_at',
            'updated_at',
        ]


class PracticeQuestionSerializer(serializers.ModelSerializer):
    """
    Exposes question content for practice without revealing correct answers or explanations prematurely.
    """
    subject_name = serializers.ReadOnlyField(source='subject.name')
    topic_name = serializers.ReadOnlyField(source='topic.name')
    exam_code = serializers.ReadOnlyField(source='subject.exam.code')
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
            'difficulty',
            'marks',
            'negative_marking',
            'subject_name',
            'topic_name',
            'exam_code',
            'set_id',
            'set_title',
            'set_content',
            'set_type',
            'set_order',
            'year',
            'slot',
            'source',
        ]


class PracticeSessionSerializer(serializers.ModelSerializer):
    """
    Serializer for recorded practice sessions.
    """
    exam_code = serializers.ReadOnlyField(source='exam.code')

    class Meta:
        model = PracticeSession
        fields = [
            'id',
            'exam_code',
            'title',
            'session_type',
            'difficulty',
            'total_questions',
            'time_limit_mins',
            'time_spent_seconds',
            'total_marks_available',
            'marks_obtained',
            'accuracy_percentage',
            'correct_count',
            'incorrect_count',
            'unanswered_count',
            'attempted_count',
            'session_data',
            'created_at',
        ]


class BookmarkSerializer(serializers.ModelSerializer):
    """
    Serializer for bookmarked questions with rich metadata.
    """
    question_id = serializers.ReadOnlyField(source='question.id')
    question_text = serializers.ReadOnlyField(source='question.question_text')
    question_type = serializers.ReadOnlyField(source='question.question_type')
    options = serializers.ReadOnlyField(source='question.options')
    correct_answer = serializers.ReadOnlyField(source='question.correct_answer')
    explanation = serializers.ReadOnlyField(source='question.explanation')
    difficulty = serializers.ReadOnlyField(source='question.difficulty')
    marks = serializers.ReadOnlyField(source='question.marks')
    negative_marking = serializers.ReadOnlyField(source='question.negative_marking')
    subject_id = serializers.ReadOnlyField(source='question.subject.id')
    subject_name = serializers.ReadOnlyField(source='question.subject.name')
    subject_code = serializers.ReadOnlyField(source='question.subject.code')
    set_title = serializers.ReadOnlyField(source='question.question_set.title')
    set_content = serializers.ReadOnlyField(source='question.question_set.content')
    set_type = serializers.ReadOnlyField(source='question.question_set.set_type')
    topic_id = serializers.ReadOnlyField(source='question.topic.id')
    topic_name = serializers.ReadOnlyField(source='question.topic.name')
    exam_code = serializers.ReadOnlyField(source='question.subject.exam.code')
    exam_name = serializers.ReadOnlyField(source='question.subject.exam.name')

    class Meta:
        model = Bookmark
        fields = [
            'id',
            'question',
            'question_id',
            'question_text',
            'question_type',
            'options',
            'correct_answer',
            'explanation',
            'difficulty',
            'marks',
            'negative_marking',
            'set_title',
            'set_content',
            'set_type',
            'subject_id',
            'subject_name',
            'subject_code',
            'topic_id',
            'topic_name',
            'exam_code',
            'exam_name',
            'created_at',
        ]



