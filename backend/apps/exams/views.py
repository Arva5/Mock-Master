from django.shortcuts import get_object_or_404
from django.db.models import Q
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from .models import Exam, Subject, Topic
from .serializers import ExamSerializer, SubjectSerializer, TopicSerializer


class ExamListView(generics.ListAPIView):
    """
    List all active examinations.
    GET /api/exams/
    """
    permission_classes = [AllowAny]
    serializer_class = ExamSerializer

    def get_queryset(self):
        return Exam.objects.filter(is_active=True).order_by('code')


class ExamSubjectsListView(generics.ListAPIView):
    """
    List all active subjects belonging to a specific exam (by ID or code).
    GET /api/exams/<exam_identifier>/subjects/
    """
    permission_classes = [AllowAny]
    serializer_class = SubjectSerializer

    def get_queryset(self):
        exam_id_or_code = self.kwargs.get('exam_identifier')
        if str(exam_id_or_code).isdigit():
            exam = get_object_or_404(Exam, id=int(exam_id_or_code), is_active=True)
        else:
            exam = get_object_or_404(Exam, code__iexact=exam_id_or_code, is_active=True)
        return Subject.objects.filter(exam=exam, is_active=True).order_by('order', 'name')


class SubjectListView(generics.ListAPIView):
    """
    List active subjects, optionally filtered by exam.
    GET /api/subjects/
    GET /api/subjects/?exam=GATE-CSE
    """
    permission_classes = [AllowAny]
    serializer_class = SubjectSerializer

    def get_queryset(self):
        queryset = Subject.objects.filter(is_active=True)
        exam_param = self.request.query_params.get('exam')
        if exam_param:
            if str(exam_param).isdigit():
                queryset = queryset.filter(exam_id=int(exam_param))
            else:
                norm = exam_param.strip().replace(' ', '-')
                queryset = queryset.filter(Q(exam__code__iexact=exam_param) | Q(exam__code__iexact=norm))
        return queryset.order_by('order', 'name')


class SubjectTopicsListView(generics.ListAPIView):
    """
    List all active topics belonging to a specific subject.
    GET /api/subjects/<subject_id>/topics/
    """
    permission_classes = [AllowAny]
    serializer_class = TopicSerializer

    def get_queryset(self):
        subject_id = self.kwargs.get('subject_id')
        subject = get_object_or_404(Subject, id=subject_id, is_active=True)
        return Topic.objects.filter(subject=subject, is_active=True).order_by('order', 'name')


class TopicListView(generics.ListAPIView):
    """
    List active topics, optionally filtered by subject.
    GET /api/topics/
    GET /api/topics/?subject=1
    """
    permission_classes = [AllowAny]
    serializer_class = TopicSerializer

    def get_queryset(self):
        queryset = Topic.objects.filter(is_active=True)
        subject_param = self.request.query_params.get('subject')
        if subject_param:
            if str(subject_param).isdigit():
                queryset = queryset.filter(subject_id=int(subject_param))
            else:
                queryset = queryset.filter(subject__name__iexact=subject_param)
        return queryset.order_by('order', 'name')
