from rest_framework import serializers
from .models import Exam, Subject, Topic


class TopicSerializer(serializers.ModelSerializer):
    class Meta:
        model = Topic
        fields = ['id', 'subject', 'name', 'description', 'order', 'is_active', 'total_questions']


class SubjectSerializer(serializers.ModelSerializer):
    topics = TopicSerializer(many=True, read_only=True)

    class Meta:
        model = Subject
        fields = ['id', 'exam', 'name', 'code', 'description', 'order', 'is_active', 'total_topics', 'total_questions', 'topics']


class ExamSerializer(serializers.ModelSerializer):
    subjects = SubjectSerializer(many=True, read_only=True)

    class Meta:
        model = Exam
        fields = ['id', 'name', 'code', 'description', 'is_active', 'total_subjects', 'total_questions', 'subjects', 'created_at']

