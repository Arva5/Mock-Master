from decimal import Decimal
from django.db.models import Q
from django.shortcuts import get_object_or_404
import re
from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import AllowAny
from apps.exams.models import Exam, Subject, Topic
from apps.tests.evaluation import evaluate_question_response
from .models import Question, QuestionType, DifficultyLevel, PracticeSession, Bookmark
from .serializers import (
    QuestionSerializer,
    PracticeQuestionSerializer,
    PracticeSessionSerializer,
    BookmarkSerializer,
)
from .pagination import QuestionPagination


class QuestionListView(generics.ListAPIView):
    """
    List questions with multi-criteria filtering and pagination.
    GET /api/questions/
    Supported query parameters:
    - exam: Exam code (e.g. GATE-CSE) or Exam ID
    - subject: Subject name, code (e.g. CS-02), or Subject ID
    - topic: Topic name or Topic ID
    - question_type (or type): MCQ, MSQ, NAT
    - difficulty: Easy, Medium, Hard
    - page: Page number (default: 1)
    - page_size: Items per page (default: 20, max: 100)
    """
    permission_classes = [AllowAny]
    serializer_class = QuestionSerializer
    pagination_class = QuestionPagination

    def get_queryset(self):
        queryset = Question.objects.filter(is_active=True).select_related(
            'subject', 'subject__exam', 'topic'
        )

        params = self.request.query_params

        # 1. Exam filter
        exam_param = params.get('exam')
        if exam_param:
            if str(exam_param).isdigit():
                queryset = queryset.filter(subject__exam_id=int(exam_param))
            else:
                queryset = queryset.filter(subject__exam__code__iexact=exam_param)

        # 2. Subject filter
        subject_param = params.get('subject')
        if subject_param:
            if str(subject_param).isdigit():
                queryset = queryset.filter(subject_id=int(subject_param))
            else:
                queryset = queryset.filter(
                    Q(subject__name__iexact=subject_param) | Q(subject__code__iexact=subject_param)
                )

        # 3. Topic filter
        topic_param = params.get('topic')
        if topic_param:
            if str(topic_param).isdigit():
                queryset = queryset.filter(topic_id=int(topic_param))
            else:
                queryset = queryset.filter(topic__name__iexact=topic_param)

        # 4. Question Type filter (with validation)
        q_type_param = params.get('question_type') or params.get('type')
        if q_type_param:
            normalized_type = q_type_param.strip().upper()
            valid_types = [choice[0] for choice in QuestionType.choices]
            if normalized_type not in valid_types:
                raise ValidationError({
                    'question_type': f"Invalid question_type '{q_type_param}'. Allowed choices: {', '.join(valid_types)}."
                })
            queryset = queryset.filter(question_type=normalized_type)

        # 5. Difficulty filter (with validation)
        diff_param = params.get('difficulty')
        if diff_param:
            norm_diff = diff_param.strip().upper()
            if norm_diff in ('MODERATE', 'MED'):
                norm_diff = DifficultyLevel.MEDIUM
            valid_difficulties = [choice[0] for choice in DifficultyLevel.choices]
            if norm_diff not in valid_difficulties:
                raise ValidationError({
                    'difficulty': f"Invalid difficulty '{diff_param}'. Allowed choices: Easy, Medium, Hard."
                })
            queryset = queryset.filter(difficulty=norm_diff)

        # 6. Year filter (via linked official test paper or question text)
        year_param = params.get('year')
        if year_param:
            year_str = str(year_param).strip()
            queryset = queryset.filter(
                Q(mock_tests__test_id__icontains=year_str) |
                Q(mock_tests__title__icontains=year_str) |
                Q(question_text__icontains=f"GATE {year_str}") |
                Q(question_text__icontains=f"GATE CSE {year_str}") |
                Q(question_text__icontains=f"[{year_str}]") |
                Q(question_text__icontains=f"({year_str})")
            ).distinct()

        return queryset.order_by('-id')


class QuestionDetailView(generics.RetrieveAPIView):
    """
    Retrieve details of a single active question.
    GET /api/questions/<id>/
    """
    permission_classes = [AllowAny]
    serializer_class = QuestionSerializer
    queryset = Question.objects.filter(is_active=True).select_related(
        'subject', 'subject__exam', 'topic'
    )


class QuestionYearsListView(APIView):
    """
    List available question paper years with question counts.
    GET /api/questions/years/
    GET /api/questions/years/?exam=GATE-CSE
    """
    permission_classes = [AllowAny]

    def get(self, request):
        exam_param = request.query_params.get('exam', 'GATE-CSE')
        from apps.tests.models import MockTest

        tests = MockTest.objects.filter(is_active=True)
        if exam_param:
            if str(exam_param).isdigit():
                tests = tests.filter(exam_id=int(exam_param))
            else:
                tests = tests.filter(exam__code__iexact=exam_param)

        years_map = {}
        for t in tests:
            match = re.search(r'\b(20\d{2})\b', t.test_id + " " + t.title)
            if match:
                y = int(match.group(1))
                q_count = t.questions.filter(is_active=True).count()
                if q_count > 0:
                    years_map[y] = years_map.get(y, 0) + q_count

        sorted_years = [
            {'year': y, 'question_count': count}
            for y, count in sorted(years_map.items(), key=lambda x: x[0], reverse=True)
        ]
        return Response({'exam': exam_param, 'years': sorted_years})


def filter_practice_questions(exam_code='GATE-CSE', subjects=None, topics=None, difficulty=None, question_types=None):
    """
    Unified filter helper for Question Bank practice and preview.
    """
    queryset = Question.objects.filter(is_active=True).select_related(
        'subject', 'subject__exam', 'topic'
    )

    if exam_code:
        norm_code = exam_code.strip().replace(' ', '-')
        queryset = queryset.filter(Q(subject__exam__code__iexact=exam_code) | Q(subject__exam__code__iexact=norm_code))

    if subjects:
        if isinstance(subjects, str):
            s_list = [s.strip() for s in subjects.split(',') if s.strip()]
        elif isinstance(subjects, (list, tuple, set)):
            s_list = [str(s).strip() for s in subjects if str(s).strip()]
        else:
            s_list = [str(subjects).strip()]

        sub_q = Q()
        for s in s_list:
            if s.isdigit():
                sub_q |= Q(subject_id=int(s))
            else:
                sub_q |= Q(subject__name__iexact=s) | Q(subject__code__iexact=s)
        queryset = queryset.filter(sub_q)

    if topics:
        if isinstance(topics, str):
            t_list = [t.strip() for t in topics.split(',') if t.strip()]
        elif isinstance(topics, (list, tuple, set)):
            t_list = [str(t).strip() for t in topics if str(t).strip()]
        else:
            t_list = [str(topics).strip()]

        top_q = Q()
        for t in t_list:
            if t.isdigit():
                top_q |= Q(topic_id=int(t))
            else:
                top_q |= Q(topic__name__iexact=t)
        queryset = queryset.filter(top_q)

    if difficulty:
        norm_diff = str(difficulty).strip().upper()
        if norm_diff in ('EASY', 'MEDIUM', 'HARD'):
            queryset = queryset.filter(difficulty=norm_diff)

    if question_types and str(question_types).strip().upper() != 'ALL':
        if isinstance(question_types, str):
            qt_list = [qt.strip().upper() for qt in question_types.split(',') if qt.strip()]
        else:
            qt_list = [str(qt).strip().upper() for qt in question_types if str(qt).strip()]
        valid_types = [qt for qt in qt_list if qt in QuestionType.values]
        if valid_types:
            queryset = queryset.filter(question_type__in=valid_types)

    return queryset


class PracticePreviewView(APIView):
    """
    Preview matching question counts and distribution before starting a practice session.
    GET /api/questions/practice/preview/
    """
    permission_classes = [AllowAny]

    def get(self, request):
        params = request.query_params
        exam_code = params.get('exam', 'GATE-CSE')
        subjects = params.get('subjects') or params.get('subject')
        topics = params.get('topics') or params.get('topic')
        difficulty = params.get('difficulty')
        question_type = params.get('question_type') or params.get('type')
        requested_count = int(params.get('count', 10))

        queryset = filter_practice_questions(
            exam_code=exam_code,
            subjects=subjects,
            topics=topics,
            difficulty=difficulty,
            question_types=question_type
        )

        total_matching = queryset.count()

        # Breakdown by question type and difficulty
        mcq_count = queryset.filter(question_type=QuestionType.MCQ).count()
        msq_count = queryset.filter(question_type=QuestionType.MSQ).count()
        nat_count = queryset.filter(question_type=QuestionType.NAT).count()
        tita_count = queryset.filter(question_type=QuestionType.TITA).count()

        easy_count = queryset.filter(difficulty=DifficultyLevel.EASY).count()
        med_count = queryset.filter(difficulty=DifficultyLevel.MEDIUM).count()
        hard_count = queryset.filter(difficulty=DifficultyLevel.HARD).count()

        return Response({
            'matching_count': total_matching,
            'requested_count': requested_count,
            'insufficient': total_matching < requested_count,
            'breakdown': {
                'types': {
                    'MCQ': mcq_count,
                    'MSQ': msq_count,
                    'NAT': nat_count,
                    'TITA': tita_count,
                },
                'difficulty': {
                    'EASY': easy_count,
                    'MEDIUM': med_count,
                    'HARD': hard_count,
                }
            }
        })


class StartPracticeSessionView(APIView):
    """
    Generate randomized, non-repeating practice questions matching selected filters.
    POST /api/questions/practice/session/
    """
    permission_classes = [AllowAny]

    def post(self, request):
        data = request.data
        exam_code = data.get('exam', 'GATE-CSE')
        session_type = data.get('session_type', 'Subject Practice')
        title = data.get('title')
        subjects = data.get('subjects') or data.get('subject')
        topics = data.get('topics') or data.get('topic')
        difficulty = data.get('difficulty', 'Mixed')
        question_type = data.get('question_type') or data.get('type', 'ALL')
        count = int(data.get('count', 10))
        time_limit_mins = int(data.get('time_limit_mins', 0))
        exclude_ids = data.get('exclude_ids', [])

        raw_code = data.get('exam') or data.get('exam_code')
        exam_code = str(raw_code).strip() if raw_code else 'GATE-CSE'

        exam = Exam.objects.filter(code__iexact=exam_code).first()
        if not exam:
            exam = Exam.objects.filter(name__iexact=exam_code).first()
        if not exam:
            exam, _ = Exam.objects.get_or_create(
                code=exam_code,
                defaults={'name': f"{exam_code} Exam", 'is_active': True}
            )

        queryset = filter_practice_questions(
            exam_code=exam_code,
            subjects=subjects,
            topics=topics,
            difficulty=difficulty,
            question_types=question_type
        )

        total_matching = queryset.count()
        if total_matching == 0:
            return Response({
                'session_id': None,
                'total_matching': 0,
                'questions': [],
                'insufficient': True,
                'message': 'No questions found matching the selected practice criteria. Please adjust your filters.'
            }, status=status.HTTP_200_OK)

        # Avoid recently repeated questions where alternatives exist
        if exclude_ids and isinstance(exclude_ids, list):
            unseen = queryset.exclude(id__in=exclude_ids)
            if unseen.count() >= count:
                pool = unseen
            else:
                pool = queryset
        else:
            pool = queryset

        # Randomize selection without duplicates within the session
        selected_questions = list(pool.order_by('?')[:count])

        # Generate a default title if not provided
        if not title:
            if subjects and isinstance(subjects, list) and len(subjects) == 1:
                title = f"{subjects[0]} Practice"
            elif subjects and isinstance(subjects, str):
                title = f"{subjects} Practice"
            else:
                title = f"Custom Practice ({difficulty})"

        # Initialize PracticeSession record
        session = PracticeSession.objects.create(
            exam=exam,
            title=title,
            session_type=session_type,
            difficulty=str(difficulty),
            total_questions=len(selected_questions),
            time_limit_mins=time_limit_mins,
            total_marks_available=sum(q.marks for q in selected_questions),
            session_data={'question_ids': [q.id for q in selected_questions]}
        )

        return Response({
            'session_id': session.id,
            'title': session.title,
            'session_type': session.session_type,
            'difficulty': session.difficulty,
            'time_limit_mins': session.time_limit_mins,
            'total_requested': count,
            'total_available': total_matching,
            'insufficient': total_matching < count,
            'questions': PracticeQuestionSerializer(selected_questions, many=True).data
        }, status=status.HTTP_201_CREATED)


class EvaluatePracticeQuestionView(APIView):
    """
    Evaluate a single question response in real time during practice mode.
    Reveals the verified correct answer and explanation immediately upon user response.
    POST /api/questions/<int:question_id>/evaluate/
    POST /api/questions/practice/evaluate-question/
    """
    permission_classes = [AllowAny]

    def post(self, request, question_id=None):
        q_id = question_id or request.data.get('question_id')
        if not q_id:
            raise ValidationError({'question_id': 'question_id is required.'})

        question = get_object_or_404(Question, id=q_id)
        response_data = request.data.get('response_data')

        is_correct, marks_awarded, negative_applied = evaluate_question_response(
            question,
            response_data,
            status='ANSWERED' if response_data is not None else 'NOT_ANSWERED'
        )

        return Response({
            'question_id': question.id,
            'is_correct': is_correct,
            'marks_awarded': str(marks_awarded),
            'negative_applied': str(negative_applied),
            'correct_answer': question.correct_answer,
            'explanation': question.explanation,
            'user_response': response_data
        }, status=status.HTTP_200_OK)


class CompletePracticeSessionView(APIView):
    """
    Finalize and calculate overall score and accuracy metrics for a practice session.
    POST /api/questions/practice/complete/
    """
    permission_classes = [AllowAny]

    def post(self, request):
        session_id = request.data.get('session_id')
        time_spent_seconds = int(request.data.get('time_spent_seconds', 0))
        responses_payload = request.data.get('responses', [])

        total_marks_available = Decimal('0.00')
        marks_obtained = Decimal('0.00')
        correct_count = 0
        incorrect_count = 0
        attempted_count = 0
        evaluated_questions = []

        for item in responses_payload:
            q_id = item.get('question_id')
            user_ans = item.get('response_data')
            status_val = item.get('status', 'ANSWERED' if user_ans is not None else 'NOT_ANSWERED')

            question = Question.objects.filter(id=q_id).select_related('subject', 'topic').first()
            if not question:
                continue

            total_marks_available += question.marks
            is_correct, marks_awarded, neg_applied = evaluate_question_response(
                question, user_ans, status_val
            )

            if is_correct is not None:
                attempted_count += 1
                if is_correct:
                    correct_count += 1
                    marks_obtained += marks_awarded
                else:
                    incorrect_count += 1
                    marks_obtained -= neg_applied

            evaluated_questions.append({
                'question_id': question.id,
                'question_text': question.question_text,
                'question_type': question.question_type,
                'options': question.options,
                'difficulty': question.difficulty,
                'subject_name': question.subject.name if question.subject else '',
                'topic_name': question.topic.name if question.topic else '',
                'marks_available': str(question.marks),
                'negative_marking': str(question.negative_marking),
                'user_response': user_ans,
                'correct_answer': question.correct_answer,
                'explanation': question.explanation,
                'is_correct': is_correct,
                'is_attempted': is_correct is not None,
                'marks_obtained': str(marks_awarded),
                'negative_applied': str(neg_applied),
                'final_score': str(marks_awarded - neg_applied)
            })

        total_questions = len(evaluated_questions)
        unanswered_count = max(0, total_questions - attempted_count)
        accuracy = round((correct_count / attempted_count) * 100, 2) if attempted_count > 0 else 0.0

        session = None
        if session_id:
            session = PracticeSession.objects.filter(id=session_id).first()
            if session:
                session.total_questions = total_questions
                session.time_spent_seconds = time_spent_seconds
                session.total_marks_available = total_marks_available
                session.marks_obtained = marks_obtained
                session.accuracy_percentage = Decimal(str(accuracy))
                session.correct_count = correct_count
                session.incorrect_count = incorrect_count
                session.unanswered_count = unanswered_count
                session.attempted_count = attempted_count
                session.session_data = {
                    'evaluated_questions': evaluated_questions
                }
                session.save()

        return Response({
            'session_id': session.id if session else None,
            'summary': {
                'total_questions': total_questions,
                'attempted_count': attempted_count,
                'correct_count': correct_count,
                'incorrect_count': incorrect_count,
                'unanswered_count': unanswered_count,
                'total_marks_available': str(total_marks_available),
                'marks_obtained': str(marks_obtained),
                'accuracy_percentage': str(accuracy),
                'time_spent_seconds': time_spent_seconds
            },
            'questions': evaluated_questions
        }, status=status.HTTP_200_OK)


class PracticeHistoryListView(generics.ListAPIView):
    """
    List recorded practice sessions.
    GET /api/questions/practice/history/
    GET /api/questions/practice/history/?exam=GATE-CSE
    """
    permission_classes = [AllowAny]
    serializer_class = PracticeSessionSerializer

    def get_queryset(self):
        queryset = PracticeSession.objects.select_related('exam').all()
        exam_param = self.request.query_params.get('exam')
        if exam_param:
            if str(exam_param).isdigit():
                queryset = queryset.filter(exam_id=int(exam_param))
            else:
                queryset = queryset.filter(exam__code__iexact=exam_param)
        return queryset.order_by('-created_at')


class BookmarkListCreateView(APIView):
    """
    List bookmarked questions with filtering, or bookmark a question.
    GET /api/questions/bookmarks/
    POST /api/questions/bookmarks/
    """
    permission_classes = [AllowAny]

    def get(self, request):
        params = request.query_params
        queryset = Bookmark.objects.select_related(
            'question',
            'question__subject',
            'question__subject__exam',
            'question__topic'
        ).all()

        exam_param = params.get('exam')
        if exam_param:
            if str(exam_param).isdigit():
                queryset = queryset.filter(question__subject__exam_id=int(exam_param))
            else:
                queryset = queryset.filter(question__subject__exam__code__iexact=exam_param)

        subject_param = params.get('subject')
        if subject_param:
            if str(subject_param).isdigit():
                queryset = queryset.filter(question__subject_id=int(subject_param))
            else:
                queryset = queryset.filter(
                    Q(question__subject__name__iexact=subject_param) |
                    Q(question__subject__code__iexact=subject_param)
                )

        topic_param = params.get('topic')
        if topic_param:
            if str(topic_param).isdigit():
                queryset = queryset.filter(question__topic_id=int(topic_param))
            else:
                queryset = queryset.filter(question__topic__name__iexact=topic_param)

        diff_param = params.get('difficulty')
        if diff_param and diff_param.upper() in ('EASY', 'MEDIUM', 'HARD'):
            queryset = queryset.filter(question__difficulty=diff_param.upper())

        type_param = params.get('question_type') or params.get('type')
        if type_param and type_param.upper() in QuestionType.values:
            queryset = queryset.filter(question__question_type=type_param.upper())

        serializer = BookmarkSerializer(queryset, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request):
        question_id = request.data.get('question_id')
        if not question_id:
            raise ValidationError({'question_id': 'question_id is required.'})

        question = get_object_or_404(Question, id=question_id)
        bookmark, created = Bookmark.objects.get_or_create(question=question)

        serializer = BookmarkSerializer(bookmark)
        return Response(
            serializer.data,
            status=status.HTTP_201_CREATED if created else status.HTTP_200_OK
        )


class BookmarkDetailDeleteView(APIView):
    """
    Remove a bookmark by its primary key.
    DELETE /api/questions/bookmarks/<int:pk>/
    """
    permission_classes = [AllowAny]

    def delete(self, request, pk):
        bookmark = get_object_or_404(Bookmark, id=pk)
        q_id = bookmark.question_id
        bookmark.delete()
        return Response({
            'success': True,
            'message': 'Bookmark removed successfully.',
            'question_id': q_id
        }, status=status.HTTP_200_OK)


class BookmarkToggleView(APIView):
    """
    Toggle bookmark status for a question.
    POST /api/questions/<int:question_id>/bookmark/
    POST /api/questions/bookmarks/toggle/
    """
    permission_classes = [AllowAny]

    def post(self, request, question_id=None):
        q_id = question_id or request.data.get('question_id')
        if not q_id:
            raise ValidationError({'question_id': 'question_id is required.'})

        question = get_object_or_404(Question, id=q_id)
        existing = Bookmark.objects.filter(question=question).first()

        if existing:
            existing.delete()
            return Response({
                'bookmarked': False,
                'question_id': question.id,
                'message': 'Question unbookmarked.'
            }, status=status.HTTP_200_OK)
        else:
            bookmark = Bookmark.objects.create(question=question)
            return Response({
                'bookmarked': True,
                'question_id': question.id,
                'bookmark_id': bookmark.id,
                'message': 'Question bookmarked.'
            }, status=status.HTTP_201_CREATED)


class BookmarkedQuestionIdsView(APIView):
    """
    List all bookmarked question IDs for fast client-side lookup.
    GET /api/questions/bookmarks/ids/
    """
    permission_classes = [AllowAny]

    def get(self, request):
        ids = list(Bookmark.objects.values_list('question_id', flat=True))
        return Response({'bookmarked_ids': ids}, status=status.HTTP_200_OK)


class BookmarkPracticeSessionView(APIView):
    """
    Generate an interactive practice drill specifically from bookmarked questions.
    POST /api/questions/bookmarks/practice/
    """
    permission_classes = [AllowAny]

    def post(self, request):
        data = request.data
        exam_code = data.get('exam', 'GATE-CSE')
        subject_param = data.get('subject')
        topic_param = data.get('topic')
        diff_param = data.get('difficulty')
        count = int(data.get('count', 20))
        bookmark_ids = data.get('bookmark_ids', [])

        raw_code = data.get('exam') or data.get('exam_code')
        exam_code = str(raw_code).strip() if raw_code else 'GATE-CSE'

        exam = Exam.objects.filter(code__iexact=exam_code).first()
        if not exam:
            exam = Exam.objects.filter(name__iexact=exam_code).first()
        if not exam:
            exam, _ = Exam.objects.get_or_create(
                code=exam_code,
                defaults={'name': f"{exam_code} Exam", 'is_active': True}
            )

        query = Bookmark.objects.select_related('question', 'question__subject').filter(
            question__is_active=True
        )

        if exam_code:
            query = query.filter(question__subject__exam__code__iexact=exam_code)

        if bookmark_ids and isinstance(bookmark_ids, list):
            query = query.filter(id__in=bookmark_ids)

        if subject_param:
            if str(subject_param).isdigit():
                query = query.filter(question__subject_id=int(subject_param))
            else:
                query = query.filter(question__subject__name__iexact=subject_param)

        if topic_param:
            if str(topic_param).isdigit():
                query = query.filter(question__topic_id=int(topic_param))
            else:
                query = query.filter(question__topic__name__iexact=topic_param)

        if diff_param and diff_param.upper() in ('EASY', 'MEDIUM', 'HARD'):
            query = query.filter(question__difficulty=diff_param.upper())

        matching_questions = [b.question for b in query.order_by('?')[:count]]

        if not matching_questions:
            return Response({
                'session_id': None,
                'total_matching': 0,
                'questions': [],
                'message': 'No bookmarked questions match the chosen filters.'
            }, status=status.HTTP_200_OK)

        session = PracticeSession.objects.create(
            exam=exam,
            title="Bookmarked Questions Practice",
            session_type="Bookmark Practice",
            difficulty=str(diff_param or 'Mixed'),
            total_questions=len(matching_questions),
            time_limit_mins=0,
            total_marks_available=sum(q.marks for q in matching_questions),
            session_data={'question_ids': [q.id for q in matching_questions]}
        )

        return Response({
            'session_id': session.id,
            'title': session.title,
            'session_type': session.session_type,
            'difficulty': session.difficulty,
            'time_limit_mins': 0,
            'total_requested': count,
            'total_available': len(matching_questions),
            'questions': PracticeQuestionSerializer(matching_questions, many=True).data
        }, status=status.HTTP_201_CREATED)


class PracticeSessionDetailView(APIView):
    """
    Retrieve scorecard results and question-by-question review of a completed practice session.
    GET /api/questions/practice/session/<int:session_id>/
    GET /api/questions/practice/session/<int:session_id>/result/
    """
    permission_classes = [AllowAny]

    def get(self, request, session_id):
        session = get_object_or_404(PracticeSession.objects.select_related('exam'), id=session_id)
        evaluated_questions = session.session_data.get('evaluated_questions', [])

        return Response({
            'session_id': session.id,
            'title': session.title,
            'session_type': session.session_type,
            'difficulty': session.difficulty,
            'exam_code': session.exam.code,
            'created_at': session.created_at.isoformat(),
            'summary': {
                'total_questions': session.total_questions,
                'attempted_count': session.attempted_count,
                'correct_count': session.correct_count,
                'incorrect_count': session.incorrect_count,
                'unanswered_count': session.unanswered_count,
                'total_marks_available': str(session.total_marks_available),
                'marks_obtained': str(session.marks_obtained),
                'accuracy_percentage': str(session.accuracy_percentage),
                'time_spent_seconds': session.time_spent_seconds,
            },
            'questions': evaluated_questions
        }, status=status.HTTP_200_OK)



