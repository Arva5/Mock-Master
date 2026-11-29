from django.urls import path
from .views import (
    ExamListView,
    ExamSubjectsListView,
    SubjectListView,
    SubjectTopicsListView,
    TopicListView,
)

urlpatterns = [
    path('exams/', ExamListView.as_view(), name='exam-list'),
    path('exams/<str:exam_identifier>/subjects/', ExamSubjectsListView.as_view(), name='exam-subjects-list'),
    path('subjects/', SubjectListView.as_view(), name='subject-list'),
    path('subjects/<int:subject_id>/topics/', SubjectTopicsListView.as_view(), name='subject-topics-list'),
    path('topics/', TopicListView.as_view(), name='topic-list'),
]

