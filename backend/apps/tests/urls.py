from django.urls import path
from .views import (
    MockTestListView,
    MockTestDetailView,
    StartTestAttemptView,
    GetTestAttemptView,
    SaveTestResponseView,
    SubmitTestAttemptView,
    TestAttemptResultView,
    TestAttemptHistoryListView,
)

urlpatterns = [
    path('', MockTestListView.as_view(), name='mock-test-list'),
    path('start/', StartTestAttemptView.as_view(), name='start-test-attempt'),
    path('attempts/history/', TestAttemptHistoryListView.as_view(), name='test-attempt-history'),
    path('attempts/<int:attempt_id>/', GetTestAttemptView.as_view(), name='get-test-attempt'),
    path('attempts/<int:attempt_id>/response/', SaveTestResponseView.as_view(), name='save-test-response'),
    path('attempts/<int:attempt_id>/submit/', SubmitTestAttemptView.as_view(), name='submit-test-attempt'),
    path('attempts/<int:attempt_id>/result/', TestAttemptResultView.as_view(), name='test-attempt-result'),
    path('<str:test_id>/', MockTestDetailView.as_view(), name='mock-test-detail'),
]
