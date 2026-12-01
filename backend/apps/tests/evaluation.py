import math
from decimal import Decimal, InvalidOperation
from django.utils import timezone
from apps.questions.models import QuestionType
from .models import ResponseStatus, AttemptStatus, TestResponse


def parse_numerical_value(val):
    """
    Parses an int, float, Decimal, or numerical string into (float_val, decimal_val).
    Returns (None, None) if parsing fails.
    """
    if val is None:
        return None, None
    if isinstance(val, (int, float, Decimal)):
        try:
            return float(val), Decimal(str(val))
        except (ValueError, InvalidOperation):
            return None, None
    if isinstance(val, str):
        cleaned = val.strip()
        if not cleaned:
            return None, None
        try:
            return float(cleaned), Decimal(cleaned)
        except (ValueError, InvalidOperation):
            try:
                f = float(cleaned)
                return f, None
            except ValueError:
                return None, None
    return None, None


def is_response_attempted(response_data, status=None):
    """
    Determines if candidate provided a response.
    Unanswered: None, empty string, empty list/dict, or NOT_VISITED/NOT_ANSWERED status.
    """
    if response_data is None:
        return False
    if isinstance(response_data, str) and response_data.strip() == "":
        return False
    if isinstance(response_data, (list, tuple, dict, set)) and len(response_data) == 0:
        return False
    if status in (ResponseStatus.NOT_VISITED, ResponseStatus.NOT_ANSWERED):
        return False
    return True


def evaluate_mcq(question, response_data):
    """
    Evaluates Multiple Choice Question.
    Awards full question.marks for matching answer, applies question.negative_marking for incorrect.
    Returns: (is_correct, marks_awarded, negative_applied)
    """
    if response_data is None:
        return None, Decimal("0.00"), Decimal("0.00")

    cand_str = str(response_data).strip().upper()
    if not cand_str:
        return None, Decimal("0.00"), Decimal("0.00")

    corr_str = str(question.correct_answer).strip().upper()
    is_correct = False

    if cand_str == corr_str:
        is_correct = True
    else:
        # Cross-check option letter vs option text mapping
        options = question.options
        if isinstance(options, (list, tuple)):
            # If corr_str is a letter (A, B, C...)
            if len(corr_str) == 1 and 'A' <= corr_str <= 'Z':
                idx = ord(corr_str) - ord('A')
                if 0 <= idx < len(options):
                    opt = options[idx]
                    opt_text = opt.get('text', '') if isinstance(opt, dict) else str(opt)
                    if cand_str == opt_text.strip().upper():
                        is_correct = True
            # If cand_str is a letter (A, B, C...)
            if not is_correct and len(cand_str) == 1 and 'A' <= cand_str <= 'Z':
                idx = ord(cand_str) - ord('A')
                if 0 <= idx < len(options):
                    opt = options[idx]
                    opt_text = opt.get('text', '') if isinstance(opt, dict) else str(opt)
                    if corr_str == opt_text.strip().upper():
                        is_correct = True

    if is_correct:
        return True, question.marks, Decimal("0.00")
    else:
        neg = question.negative_marking if (question.negative_marking and question.negative_marking > Decimal("0.00")) else Decimal("0.00")
        return False, Decimal("0.00"), neg


def evaluate_msq(question, response_data):
    """
    Evaluates Multiple Select Question.
    Full marks only when selected options exactly match correct options.
    Partial matches and incorrect selections receive zero marks.
    Negative marking applied only if question.negative_marking > 0.
    Returns: (is_correct, marks_awarded, negative_applied)
    """
    if response_data is None:
        return None, Decimal("0.00"), Decimal("0.00")

    # Normalize candidate response into a set of uppercase strings
    if isinstance(response_data, (list, tuple, set)):
        cand_set = {str(x).strip().upper() for x in response_data if str(x).strip()}
    elif isinstance(response_data, str):
        cleaned = response_data.strip()
        if not cleaned:
            return None, Decimal("0.00"), Decimal("0.00")
        cand_set = {s.strip().upper() for s in cleaned.split(',') if s.strip()}
    else:
        cand_set = {str(response_data).strip().upper()}

    if not cand_set:
        return None, Decimal("0.00"), Decimal("0.00")

    # Normalize correct answer into a set of uppercase strings
    corr = question.correct_answer
    if isinstance(corr, (list, tuple, set)):
        corr_set = {str(x).strip().upper() for x in corr if str(x).strip()}
    elif isinstance(corr, str):
        corr_set = {s.strip().upper() for s in corr.split(',') if s.strip()}
    else:
        corr_set = {str(corr).strip().upper()}

    is_correct = (cand_set == corr_set)

    if is_correct:
        return True, question.marks, Decimal("0.00")
    else:
        neg = question.negative_marking if (question.negative_marking and question.negative_marking > Decimal("0.00")) else Decimal("0.00")
        return False, Decimal("0.00"), neg


def evaluate_nat(question, response_data):
    """
    Evaluates Numerical Answer Type Question.
    Supports:
    - Exact decimal or integer values (with standard precision tolerance 1e-4)
    - Numerical range dict: {'min': 10.0, 'max': 12.0} or {'from': 10, 'to': 12}
    - Value with tolerance dict: {'value': 10.0, 'tolerance': 0.5}
    - Range string: "10 to 12" or "10 - 12"
    Negative marking applied only if explicitly configured > 0 on the question.
    Returns: (is_correct, marks_awarded, negative_applied)
    """
    if response_data is None or str(response_data).strip() == "":
        return None, Decimal("0.00"), Decimal("0.00")

    cand_float, cand_dec = parse_numerical_value(response_data)
    neg = question.negative_marking if (question.negative_marking and question.negative_marking > Decimal("0.00")) else Decimal("0.00")

    if cand_float is None:
        return False, Decimal("0.00"), neg

    corr = question.correct_answer
    is_correct = False

    if isinstance(corr, dict):
        min_v = corr.get('min', corr.get('from'))
        max_v = corr.get('max', corr.get('to'))
        val_v = corr.get('value')
        tol_v = corr.get('tolerance')

        if min_v is not None and max_v is not None:
            f_min, _ = parse_numerical_value(min_v)
            f_max, _ = parse_numerical_value(max_v)
            if f_min is not None and f_max is not None:
                if (f_min - 1e-9) <= cand_float <= (f_max + 1e-9):
                    is_correct = True
        elif val_v is not None:
            f_val, _ = parse_numerical_value(val_v)
            f_tol, _ = parse_numerical_value(tol_v) if tol_v is not None else (1e-4, None)
            if f_val is not None:
                tolerance = f_tol if f_tol is not None else 1e-4
                if abs(cand_float - f_val) <= (tolerance + 1e-9):
                    is_correct = True
    elif isinstance(corr, str) and ('to' in corr.lower() or '-' in corr):
        parts = corr.lower().split('to') if 'to' in corr.lower() else corr.split('-')
        if len(parts) == 2:
            f_min, _ = parse_numerical_value(parts[0])
            f_max, _ = parse_numerical_value(parts[1])
            if f_min is not None and f_max is not None:
                if (f_min - 1e-9) <= cand_float <= (f_max + 1e-9):
                    is_correct = True
    else:
        corr_float, corr_dec = parse_numerical_value(corr)
        if corr_float is not None:
            if cand_dec is not None and corr_dec is not None and cand_dec == corr_dec:
                is_correct = True
            elif math.isclose(cand_float, corr_float, rel_tol=1e-5, abs_tol=1e-4):
                is_correct = True

    if is_correct:
        return True, question.marks, Decimal("0.00")
    else:
        return False, Decimal("0.00"), neg


def evaluate_tita(question, response_data):
    """
    Evaluates CAT TITA (Type In The Answer / Non-MCQ) question.
    Candidate enters a numerical value (e.g. 15, 31) or string (e.g. 4123).
    Full marks (e.g. +3.00) awarded for matching answer; zero negative marking.
    Returns: (is_correct, marks_awarded, negative_applied)
    """
    if response_data is None:
        return None, Decimal("0.00"), Decimal("0.00")

    cand_str = str(response_data).strip()
    if not cand_str:
        return None, Decimal("0.00"), Decimal("0.00")

    corr = question.correct_answer
    is_correct = False

    # 1. Numerical equivalence check (e.g. 15 == 15.0 or tolerance)
    cand_float, cand_dec = parse_numerical_value(cand_str)
    if cand_float is not None:
        corr_float, corr_dec = parse_numerical_value(corr)
        if corr_float is not None:
            if cand_dec is not None and corr_dec is not None and cand_dec == corr_dec:
                is_correct = True
            elif math.isclose(cand_float, corr_float, rel_tol=1e-5, abs_tol=1e-4):
                is_correct = True

    # 2. Exact string match (e.g. "4123" for sentence order / jumbles)
    if not is_correct:
        corr_str = str(corr).strip()
        if cand_str.lower() == corr_str.lower():
            is_correct = True

    # Zero negative marking for TITA
    if is_correct:
        return True, question.marks, Decimal("0.00")
    else:
        return False, Decimal("0.00"), Decimal("0.00")


def evaluate_question_response(question, response_data, status=None):
    """
    Dispatches evaluation to question type specific logic.
    Returns: (is_correct, marks_awarded, negative_applied)
    """
    if not is_response_attempted(response_data, status):
        return None, Decimal("0.00"), Decimal("0.00")

    q_type = question.question_type
    if q_type == QuestionType.MCQ:
        return evaluate_mcq(question, response_data)
    elif q_type == QuestionType.MSQ:
        return evaluate_msq(question, response_data)
    elif q_type == QuestionType.NAT:
        return evaluate_nat(question, response_data)
    elif q_type == QuestionType.TITA:
        return evaluate_tita(question, response_data)
    return None, Decimal("0.00"), Decimal("0.00")


def evaluate_attempt(attempt):
    """
    Evaluates candidate responses, updates individual response records,
    and calculates aggregate score, counts, and accuracy on TestAttempt.
    Safe and idempotent: Evaluates only once.
    """
    if attempt.is_evaluated:
        return attempt

    responses = attempt.responses.select_related('question').all()
    total_questions = attempt.test.questions.count() or responses.count()
    total_marks_available = Decimal("0.00")
    marks_obtained = Decimal("0.00")
    correct_count = 0
    incorrect_count = 0
    attempted_count = 0

    # Ensure marks available reflects all questions in the test
    test_questions = attempt.test.questions.all()
    if test_questions.exists():
        for q in test_questions:
            total_marks_available += q.marks
    else:
        for r in responses:
            total_marks_available += r.question.marks

    responses_to_update = []

    for r in responses:
        q = r.question
        is_attempted = is_response_attempted(r.response_data, r.status)

        if not is_attempted:
            r.is_correct = None
            r.marks_obtained = Decimal("0.00")
            r.negative_marks_applied = Decimal("0.00")
        else:
            attempted_count += 1
            is_correct, marks_awarded, neg_applied = evaluate_question_response(q, r.response_data, r.status)
            r.is_correct = is_correct
            r.marks_obtained = marks_awarded
            r.negative_marks_applied = neg_applied

            if is_correct:
                correct_count += 1
                marks_obtained += marks_awarded
            else:
                incorrect_count += 1
                marks_obtained -= neg_applied

        responses_to_update.append(r)

    if responses_to_update:
        TestResponse.objects.bulk_update(
            responses_to_update,
            ['is_correct', 'marks_obtained', 'negative_marks_applied']
        )

    unanswered_count = max(0, total_questions - attempted_count)
    accuracy = Decimal("0.00")
    if attempted_count > 0:
        acc_val = round((correct_count / attempted_count) * 100, 2)
        accuracy = Decimal(str(acc_val))

    attempt.total_marks_available = total_marks_available
    attempt.marks_obtained = marks_obtained
    attempt.total_questions = total_questions
    attempt.correct_count = correct_count
    attempt.incorrect_count = incorrect_count
    attempt.unanswered_count = unanswered_count
    attempt.attempted_count = attempted_count
    attempt.accuracy_percentage = accuracy
    attempt.is_evaluated = True
    attempt.evaluated_at = timezone.now()

    attempt.save(update_fields=[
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
    ])

    return attempt

