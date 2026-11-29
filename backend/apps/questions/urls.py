from django.urls import path
from .views import (
    QuestionListView,
    QuestionDetailView,
    QuestionYearsListView,
    PracticePreviewView,
    StartPracticeSessionView,
    EvaluatePracticeQuestionView,
    CompletePracticeSessionView,
    PracticeHistoryListView,
    BookmarkListCreateView,
    BookmarkDetailDeleteView,
    BookmarkToggleView,
    BookmarkedQuestionIdsView,
    BookmarkPracticeSessionView,
    PracticeSessionDetailView,
)

urlpatterns = [
    path('questions/', QuestionListView.as_view(), name='question-list'),
    path('questions/years/', QuestionYearsListView.as_view(), name='question-years-list'),
    path('questions/bookmarks/', BookmarkListCreateView.as_view(), name='bookmark-list-create'),
    path('questions/bookmarks/ids/', BookmarkedQuestionIdsView.as_view(), name='bookmarked-question-ids'),
    path('questions/bookmarks/toggle/', BookmarkToggleView.as_view(), name='bookmark-toggle-post'),
    path('questions/bookmarks/practice/', BookmarkPracticeSessionView.as_view(), name='bookmark-practice'),
    path('questions/bookmarks/<int:pk>/', BookmarkDetailDeleteView.as_view(), name='bookmark-detail-delete'),
    path('questions/practice/preview/', PracticePreviewView.as_view(), name='practice-preview'),
    path('questions/practice/session/', StartPracticeSessionView.as_view(), name='start-practice-session'),
    path('questions/practice/session/<int:session_id>/', PracticeSessionDetailView.as_view(), name='practice-session-detail'),
    path('questions/practice/session/<int:session_id>/result/', PracticeSessionDetailView.as_view(), name='practice-session-result'),
    path('questions/practice/evaluate-question/', EvaluatePracticeQuestionView.as_view(), name='evaluate-practice-question'),
    path('questions/practice/complete/', CompletePracticeSessionView.as_view(), name='complete-practice-session'),
    path('questions/practice/history/', PracticeHistoryListView.as_view(), name='practice-history'),
    path('questions/<int:question_id>/evaluate/', EvaluatePracticeQuestionView.as_view(), name='evaluate-question-by-id'),
    path('questions/<int:question_id>/bookmark/', BookmarkToggleView.as_view(), name='bookmark-toggle-by-question'),
    path('questions/<int:pk>/', QuestionDetailView.as_view(), name='question-detail'),
]



