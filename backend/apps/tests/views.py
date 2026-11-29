from decimal import Decimal
from django.utils import timezone
from django.shortcuts import get_object_or_404
from django.db import transaction
from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from rest_framework.exceptions import ValidationError

from apps.exams.models import Exam
from apps.questions.models import Question, PracticeSession
from .models import MockTest, TestAttempt, TestResponse, TestType, AttemptStatus, ResponseStatus
from .serializers import (
    MockTestSerializer,
    CandidateQuestionSerializer,
    TestAttemptSerializer,
    TestResponseSerializer,
    TestResultSerializer,
    TestAttemptHistorySerializer,
)
from .evaluation import evaluate_attempt


STANDARD_GATE_INSTRUCTIONS = [
    "Total examination duration is configured in minutes. The countdown timer starts automatically upon launching.",
    "The clock will be set at the top utility bar and remaining time will be displayed throughout the test.",
    "MCQ questions have four choices with strictly ONE correct option.",
    "MSQ questions may have one or more options correct without partial marking.",
    "NAT questions require direct numerical answer input using decimal numbers or integers.",
    "The question palette displays real-time status: Not Visited, Not Answered, Answered, and Marked for Review.",
    "Clicking 'Save & Next' saves the selected response and moves to the next question.",
    "Clicking 'Clear Response' resets any selected option for the current question.",
    "The examination auto-submits when the countdown reaches 00:00:00."
]


def ensure_mock_test(exam, test_id, title=None, duration_mins=180, total_questions=65, total_marks=100.0, test_type='Full-Length', difficulty='Moderate to Hard', overview='', marking_scheme=''):
    """
    Retrieves or initializes a MockTest in the database, associating questions from the Question Bank.
    """
    test = MockTest.objects.filter(test_id=test_id).first()
    if not test:
        test = MockTest.objects.create(
            exam=exam,
            test_id=test_id,
            title=title or f"{exam.code} Mock Examination ({test_id})",
            test_type=test_type,
            duration_mins=duration_mins,
            total_questions=total_questions,
            total_marks=Decimal(str(total_marks)),
            difficulty=difficulty,
            overview=overview or f"Standardized {test_type} examination aligned with {exam.code} benchmarks.",
            marking_scheme=marking_scheme or "MCQ 1-Mark: +1.00 / -0.33. MCQ 2-Mark: +2.00 / -0.66. NAT/MSQ carry no negative penalty.",
            instructions=STANDARD_GATE_INSTRUCTIONS,
            is_active=True
        )

    # Ensure test has target number of questions linked from available active questions
    target_count = test.total_questions if test.total_questions else total_questions
    if test.test_type == 'Full-Length' and ('FLT' in test.test_id or test_id.startswith('GATE-FLT')):
        target_count = max(target_count, 65)

    current_count = test.questions.count()
    if current_count < target_count:
        existing_ids = set(test.questions.values_list('id', flat=True))
        needed = target_count - current_count
        additional_qs = list(
            Question.objects.filter(subject__exam=exam, is_active=True)
            .exclude(id__in=existing_ids)[:needed]
        )
        if additional_qs:
            test.questions.add(*additional_qs)
            test.total_questions = test.questions.count()
            test.save(update_fields=['total_questions'])
        elif current_count > 0 and test.total_questions != current_count:
            test.total_questions = current_count
            test.save(update_fields=['total_questions'])
    elif test.total_questions != current_count:
        test.total_questions = current_count
        test.save(update_fields=['total_questions'])

    return test


class MockTestListView(generics.ListAPIView):
    """
    List all active mock tests, optionally filtered by exam.
    GET /api/tests/
    GET /api/tests/?exam=GATE-CSE
    """
    permission_classes = [AllowAny]
    serializer_class = MockTestSerializer

    def get_queryset(self):
        queryset = MockTest.objects.filter(is_active=True)
        exam_param = self.request.query_params.get('exam')
        if exam_param:
            if str(exam_param).isdigit():
                queryset = queryset.filter(exam_id=int(exam_param))
            else:
                queryset = queryset.filter(exam__code__iexact=exam_param)
        return queryset.order_by('test_id')


class MockTestDetailView(generics.RetrieveAPIView):
    """
    Retrieve full details and instructions for a specific mock test.
    GET /api/tests/<test_id>/
    """
    permission_classes = [AllowAny]
    serializer_class = MockTestSerializer
    lookup_field = 'test_id'

    def get_object(self):
        test_id = self.kwargs.get('test_id')
        raw_code = self.request.query_params.get('exam')
        exam_code = str(raw_code).strip() if raw_code else 'GATE-CSE'
        exam = Exam.objects.filter(code__iexact=exam_code).first()
        if not exam:
            exam = Exam.objects.filter(name__iexact=exam_code).first()
        if not exam:
            exam, _ = Exam.objects.get_or_create(
                code='GATE-CSE',
                defaults={'name': 'GATE CSE', 'is_active': True}
            )
        return ensure_mock_test(exam, test_id)


class StartTestAttemptView(APIView):
    """
    Start a new test attempt or resume an active one.
    POST /api/tests/start/
    Payload:
    {
        "test_id": "GATE-FLT-01",
        "exam_code": "GATE-CSE",
        "duration_mins": 180,
        "resume": false
    }
    """
    permission_classes = [AllowAny]

    def post(self, request):
        test_id = request.data.get('test_id')
        raw_code = request.data.get('exam_code')
        exam_code = str(raw_code).strip() if raw_code else 'GATE-CSE'
        resume = request.data.get('resume', False)

        if not test_id:
            raise ValidationError({'test_id': 'test_id is required.'})

        exam = Exam.objects.filter(code__iexact=exam_code).first()
        if not exam:
            exam = Exam.objects.filter(name__iexact=exam_code).first()
        if not exam:
            exam, _ = Exam.objects.get_or_create(
                code='GATE-CSE',
                defaults={'name': 'GATE CSE', 'is_active': True}
            )

        # Resolve or create test
        custom_title = request.data.get('title')
        custom_duration = int(request.data.get('duration_mins', 180))
        custom_qs_count = int(request.data.get('total_questions', 65))
        custom_type = request.data.get('test_type', 'Full-Length')
        custom_difficulty = request.data.get('difficulty', 'Moderate to Hard')

        test = ensure_mock_test(
            exam=exam,
            test_id=test_id,
            title=custom_title,
            duration_mins=custom_duration,
            total_questions=custom_qs_count,
            test_type=custom_type,
            difficulty=custom_difficulty
        )

        with transaction.atomic():
            # Check for existing IN_PROGRESS attempt if resume requested
            if resume:
                existing = TestAttempt.objects.filter(
                    test=test,
                    status=AttemptStatus.IN_PROGRESS
                ).first()
                if existing:
                    # Calculate true elapsed time from server clock
                    now = timezone.now()
                    elapsed_seconds = int((now - existing.started_at).total_seconds())
                    total_allowed_seconds = existing.duration_mins * 60
                    remaining = max(0, total_allowed_seconds - elapsed_seconds)

                    if remaining == 0:
                        existing.status = AttemptStatus.EXPIRED
                        existing.completed_at = now
                        existing.time_remaining_seconds = 0
                        existing.save()
                        evaluate_attempt(existing)
                    else:
                        existing.time_remaining_seconds = remaining
                        existing.save()
                        return self._format_attempt_payload(existing, is_created=False)

            # Create fresh attempt
            duration = test.duration_mins
            attempt = TestAttempt.objects.create(
                test=test,
                exam=exam,
                status=AttemptStatus.IN_PROGRESS,
                duration_mins=duration,
                time_remaining_seconds=duration * 60
            )

            # Prepare questions list
            questions = list(test.questions.all().order_by('id'))
            if not questions:
                # Fallback to any active questions for this exam
                questions = list(Question.objects.filter(subject__exam=exam, is_active=True)[:test.total_questions])
                if questions:
                    test.questions.set(questions)

            # Initialize response records for each question
            responses_to_create = []
            for order, q in enumerate(questions, start=1):
                responses_to_create.append(
                    TestResponse(
                        attempt=attempt,
                        question=q,
                        question_order=order,
                        status=ResponseStatus.NOT_VISITED,
                        response_data=None
                    )
                )
            if responses_to_create:
                TestResponse.objects.bulk_create(responses_to_create)

        return self._format_attempt_payload(attempt, is_created=True)

    def _format_attempt_payload(self, attempt, is_created=True):
        test = attempt.test
        questions = list(test.questions.all().order_by('id'))

        # Fetch all saved responses for this attempt
        responses = TestResponse.objects.filter(attempt=attempt).select_related('question')
        responses_map = {}
        for r in responses:
            responses_map[r.question_id] = {
                'question_id': r.question_id,
                'question_order': r.question_order,
                'response_data': r.response_data,
                'status': r.status,
                'updated_at': r.updated_at.isoformat()
            }

        return Response({
            'attempt_id': attempt.id,
            'test': MockTestSerializer(test).data,
            'status': attempt.status,
            'duration_mins': attempt.duration_mins,
            'time_remaining_seconds': attempt.time_remaining_seconds,
            'started_at': attempt.started_at.isoformat(),
            'questions': CandidateQuestionSerializer(questions, many=True).data,
            'responses': responses_map
        }, status=status.HTTP_201_CREATED if is_created else status.HTTP_200_OK)


class GetTestAttemptView(APIView):
    """
    Retrieve current attempt state and calculate accurate remaining time.
    GET /api/tests/attempts/<int:attempt_id>/
    """
    permission_classes = [AllowAny]

    def get(self, request, attempt_id):
        attempt = get_object_or_404(TestAttempt, id=attempt_id)

        # Server-side timer calculation
        if attempt.status == AttemptStatus.IN_PROGRESS:
            now = timezone.now()
            elapsed_seconds = int((now - attempt.started_at).total_seconds())
            total_allowed_seconds = attempt.duration_mins * 60
            remaining = max(0, total_allowed_seconds - elapsed_seconds)

            if remaining == 0:
                attempt.status = AttemptStatus.EXPIRED
                attempt.completed_at = now
                attempt.time_remaining_seconds = 0
                attempt.save()
                evaluate_attempt(attempt)
            else:
                attempt.time_remaining_seconds = remaining
                attempt.save()

        test = attempt.test
        questions = list(test.questions.all().order_by('id'))
        responses = TestResponse.objects.filter(attempt=attempt).select_related('question')
        responses_map = {
            r.question_id: {
                'question_id': r.question_id,
                'question_order': r.question_order,
                'response_data': r.response_data,
                'status': r.status,
                'updated_at': r.updated_at.isoformat()
            }
            for r in responses
        }

        return Response({
            'attempt_id': attempt.id,
            'test': MockTestSerializer(test).data,
            'status': attempt.status,
            'duration_mins': attempt.duration_mins,
            'time_remaining_seconds': attempt.time_remaining_seconds,
            'started_at': attempt.started_at.isoformat(),
            'completed_at': attempt.completed_at.isoformat() if attempt.completed_at else None,
            'questions': CandidateQuestionSerializer(questions, many=True).data,
            'responses': responses_map
        })


class SaveTestResponseView(APIView):
    """
    Save candidate answer and update question palette status.
    POST /api/tests/attempts/<int:attempt_id>/response/
    Payload:
    {
        "question_id": 1,
        "response_data": "A",
        "status": "ANSWERED",
        "time_remaining_seconds": 10740
    }
    """
    permission_classes = [AllowAny]

    def post(self, request, attempt_id):
        attempt = get_object_or_404(TestAttempt, id=attempt_id)

        # Check if attempt is already closed
        if attempt.status != AttemptStatus.IN_PROGRESS:
            return Response(
                {'detail': f"Cannot save response. Test attempt is {attempt.status}."},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Server-side timer verification: check if time has genuinely run out
        now = timezone.now()
        elapsed_seconds = int((now - attempt.started_at).total_seconds())
        total_allowed_seconds = attempt.duration_mins * 60
        server_remaining = max(0, total_allowed_seconds - elapsed_seconds)

        if server_remaining <= 0:
            attempt.status = AttemptStatus.EXPIRED
            attempt.completed_at = now
            attempt.time_remaining_seconds = 0
            attempt.save(update_fields=['status', 'completed_at', 'time_remaining_seconds'])
            evaluate_attempt(attempt)
            return Response(
                {'detail': "Cannot save response. Examination time has expired."},
                status=status.HTTP_400_BAD_REQUEST
            )

        question_id = request.data.get('question_id')
        response_data = request.data.get('response_data')
        resp_status = request.data.get('status')
        client_time_remaining = request.data.get('time_remaining_seconds')

        if not question_id:
            raise ValidationError({'question_id': 'question_id is required.'})

        if resp_status not in ResponseStatus.values:
            raise ValidationError({
                'status': f"Invalid status '{resp_status}'. Allowed choices: {', '.join(ResponseStatus.values)}."
            })

        question = get_object_or_404(Question, id=question_id)

        # Prevent timer extension: client time cannot exceed true server remaining time
        if client_time_remaining is not None:
            safe_time_remaining = min(server_remaining, max(0, int(client_time_remaining)))
        else:
            safe_time_remaining = server_remaining

        with transaction.atomic():
            test_response, created = TestResponse.objects.get_or_create(
                attempt=attempt,
                question=question,
                defaults={
                    'status': resp_status,
                    'response_data': response_data
                }
            )
            if not created:
                test_response.status = resp_status
                test_response.response_data = response_data
                test_response.save(update_fields=['status', 'response_data', 'updated_at'])

            attempt.time_remaining_seconds = safe_time_remaining
            attempt.save(update_fields=['time_remaining_seconds'])

        return Response({
            'success': True,
            'question_id': question.id,
            'status': test_response.status,
            'response_data': test_response.response_data,
            'time_remaining_seconds': attempt.time_remaining_seconds,
            'updated_at': test_response.updated_at.isoformat()
        })


class SubmitTestAttemptView(APIView):
    """
    Finalize and submit a test attempt.
    POST /api/tests/attempts/<int:attempt_id>/submit/
    """
    permission_classes = [AllowAny]

    def post(self, request, attempt_id):
        with transaction.atomic():
            attempt = TestAttempt.objects.select_for_update().filter(id=attempt_id).first()
            if not attempt:
                return Response({'detail': "Test attempt not found."}, status=status.HTTP_404_NOT_FOUND)

            # Prevent double submission
            if attempt.status != AttemptStatus.IN_PROGRESS:
                return Response(
                    {'detail': f"Test attempt is already {attempt.status}."},
                    status=status.HTTP_400_BAD_REQUEST
                )

            now = timezone.now()
            attempt.status = AttemptStatus.SUBMITTED
            attempt.completed_at = now

            # Server timer check
            elapsed_seconds = int((now - attempt.started_at).total_seconds())
            total_allowed = attempt.duration_mins * 60
            server_remaining = max(0, total_allowed - elapsed_seconds)

            client_remaining = request.data.get('time_remaining_seconds')
            if client_remaining is not None:
                attempt.time_remaining_seconds = min(server_remaining, max(0, int(client_remaining)))
            else:
                attempt.time_remaining_seconds = server_remaining

            attempt.save()

            # Calculate palette summary
            responses = attempt.responses.all()
            total_questions = attempt.test.questions.count()
            answered = responses.filter(status=ResponseStatus.ANSWERED).count()
            marked_for_review = responses.filter(status=ResponseStatus.MARKED_FOR_REVIEW).count()
            answered_marked = responses.filter(status=ResponseStatus.ANSWERED_AND_MARKED_FOR_REVIEW).count()
            not_answered = responses.filter(status=ResponseStatus.NOT_ANSWERED).count()
            not_visited = max(0, total_questions - (answered + marked_for_review + answered_marked + not_answered))

            # Evaluate test attempt (calculates marks, accuracy, counts, and response-level results)
            evaluate_attempt(attempt)

        return Response({
            'success': True,
            'attempt_id': attempt.id,
            'status': attempt.status,
            'completed_at': attempt.completed_at.isoformat(),
            'time_remaining_seconds': attempt.time_remaining_seconds,
            'summary': {
                'total_questions': total_questions,
                'answered': answered,
                'marked_for_review': marked_for_review,
                'answered_and_marked_for_review': answered_marked,
                'not_answered': not_answered,
                'not_visited': not_visited
            },
            'result': {
                'total_marks_available': str(attempt.total_marks_available),
                'marks_obtained': str(attempt.marks_obtained),
                'correct_count': attempt.correct_count,
                'incorrect_count': attempt.incorrect_count,
                'unanswered_count': attempt.unanswered_count,
                'attempted_count': attempt.attempted_count,
                'accuracy_percentage': str(attempt.accuracy_percentage),
            }
        })


class TestAttemptResultView(APIView):
    """
    Retrieve evaluation results and question-level breakdown for a completed test attempt.
    GET /api/tests/attempts/<int:attempt_id>/result/
    """
    permission_classes = [AllowAny]

    def get(self, request, attempt_id):
        attempt = get_object_or_404(
            TestAttempt.objects.select_related('test', 'exam').prefetch_related(
                'responses__question__subject',
                'responses__question__topic'
            ),
            id=attempt_id
        )

        if attempt.status == AttemptStatus.IN_PROGRESS:
            return Response(
                {'detail': "Examination is in progress. Results are accessible only after submission."},
                status=status.HTTP_400_BAD_REQUEST
            )

        if not attempt.is_evaluated:
            evaluate_attempt(attempt)

        serializer = TestResultSerializer(attempt)
        return Response(serializer.data, status=status.HTTP_200_OK)


class TestAttemptHistoryListView(generics.ListAPIView):
    """
    List completed test attempts with score, status, and accuracy history.
    Supports filtering by exam, test_type, and date.
    Can also include practice sessions when requested.
    GET /api/tests/attempts/history/
    GET /api/tests/attempts/history/?exam=GATE-CSE&test_type=Full-Length&date=2026-11-03
    """
    permission_classes = [AllowAny]
    serializer_class = TestAttemptHistorySerializer

    def get_queryset(self):
        queryset = TestAttempt.objects.filter(
            status__in=[AttemptStatus.SUBMITTED, AttemptStatus.EXPIRED]
        ).select_related('test', 'exam')

        exam_param = self.request.query_params.get('exam')
        if exam_param:
            if str(exam_param).isdigit():
                queryset = queryset.filter(exam_id=int(exam_param))
            else:
                queryset = queryset.filter(exam__code__iexact=exam_param)

        test_id_param = self.request.query_params.get('test_id')
        if test_id_param:
            queryset = queryset.filter(test__test_id=test_id_param)

        test_type_param = self.request.query_params.get('test_type')
        if test_type_param and test_type_param.upper() not in ('ALL', 'PRACTICE'):
            queryset = queryset.filter(test__test_type__iexact=test_type_param)

        date_param = self.request.query_params.get('date')
        if date_param:
            queryset = queryset.filter(completed_at__date=date_param)

        return queryset.order_by('-completed_at', '-id')

    def list(self, request, *args, **kwargs):
        test_type_param = (request.query_params.get('test_type') or '').strip()
        include_practice = request.query_params.get('include_practice', '').lower() in ('true', '1')

        # If user explicitly asks for Practice only
        if test_type_param.upper() == 'PRACTICE':
            return Response(self._get_practice_sessions(request), status=status.HTTP_200_OK)

        # Standard Mock Tests queryset
        mock_tests_data = list(self.serializer_class(self.get_queryset(), many=True).data)

        # If user requests ALL or include_practice=True, merge practice sessions
        if include_practice or test_type_param.upper() == 'ALL':
            practice_data = self._get_practice_sessions(request)
            combined = mock_tests_data + practice_data
            # Sort combined by completed_at descending (or started_at / created_at)
            combined.sort(key=lambda x: str(x.get('completed_at') or ''), reverse=True)
            return Response(combined, status=status.HTTP_200_OK)

        return Response(mock_tests_data, status=status.HTTP_200_OK)

    def _get_practice_sessions(self, request):
        exam_param = request.query_params.get('exam')
        date_param = request.query_params.get('date')

        p_qs = PracticeSession.objects.select_related('exam').all()
        if exam_param:
            if str(exam_param).isdigit():
                p_qs = p_qs.filter(exam_id=int(exam_param))
            else:
                p_qs = p_qs.filter(exam__code__iexact=exam_param)

        if date_param:
            p_qs = p_qs.filter(created_at__date=date_param)

        results = []
        for s in p_qs.order_by('-created_at'):
            results.append({
                'id': s.id,
                'session_id': s.id,
                'record_type': 'practice',
                'test_id': f"PRAC-{s.id}",
                'test_title': s.title,
                'test_type': s.session_type,
                'exam_code': s.exam.code,
                'exam_name': s.exam.name,
                'status': 'SUBMITTED',
                'started_at': s.created_at.isoformat(),
                'completed_at': s.created_at.isoformat(),
                'duration_mins': s.time_limit_mins,
                'time_remaining_seconds': 0,
                'total_marks_available': str(s.total_marks_available),
                'marks_obtained': str(s.marks_obtained),
                'total_questions': s.total_questions,
                'correct_count': s.correct_count,
                'incorrect_count': s.incorrect_count,
                'unanswered_count': s.unanswered_count,
                'attempted_count': s.attempted_count,
                'accuracy_percentage': str(s.accuracy_percentage),
            })
        return results


