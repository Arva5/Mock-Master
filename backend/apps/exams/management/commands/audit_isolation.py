from django.core.management.base import BaseCommand
from django.db.models import F, Q
from apps.exams.models import Exam, Subject, Topic
from apps.questions.models import Question, QuestionSet, QuestionType, PracticeSession, Bookmark
from apps.tests.models import MockTest, TestAttempt, TestResponse


class Command(BaseCommand):
    help = "Perform a complete database isolation audit for GATE CSE and CAT."

    def handle(self, *args, **options):
        self.stdout.write("=" * 80)
        self.stdout.write("AUDIT: GATE CSE & CAT COMPLETE DATABASE ISOLATION")
        self.stdout.write("=" * 80)

        # 1. Exams Check
        gate_exam = Exam.objects.filter(code='GATE-CSE').first()
        cat_exam = Exam.objects.filter(code='CAT').first()

        self.stdout.write(f"\n[1] EXAM RECORDS:")
        self.stdout.write(f"  • GATE Exam: ID={gate_exam.id}, Code='{gate_exam.code}', Active={gate_exam.is_active}")
        self.stdout.write(f"  • CAT Exam : ID={cat_exam.id}, Code='{cat_exam.code}', Active={cat_exam.is_active}")

        # 2. Question Counts & Foreign Key Relationships
        total_questions = Question.objects.count()
        gate_questions = Question.objects.filter(subject__exam=gate_exam)
        cat_questions = Question.objects.filter(subject__exam=cat_exam)
        other_questions = Question.objects.exclude(subject__exam__in=[gate_exam, cat_exam])

        gate_count = gate_questions.count()
        cat_count = cat_questions.count()
        other_count = other_questions.count()

        null_subjects = Question.objects.filter(subject__isnull=True).count()
        null_topics = Question.objects.filter(topic__isnull=True).count()
        topic_subject_mismatch = Question.objects.exclude(topic__subject=F('subject')).count()

        self.stdout.write(f"\n[2] QUESTION COUNTS & FOREIGN KEYS:")
        self.stdout.write(f"  • Total Questions in DB     : {total_questions}")
        self.stdout.write(f"  • GATE CSE Questions        : {gate_count}")
        self.stdout.write(f"  • CAT Questions             : {cat_count}")
        self.stdout.write(f"  • Questions in Other Exams  : {other_count}")
        self.stdout.write(f"  • Questions w/ Null Subject : {null_subjects}")
        self.stdout.write(f"  • Questions w/ Null Topic   : {null_topics}")
        self.stdout.write(f"  • Topic-Subject Mismatches  : {topic_subject_mismatch}")

        # 3. Cross-Exam Contamination in Questions
        # GATE question text/source/type vs CAT
        gate_cat_source = gate_questions.filter(Q(source__icontains='CAT') | Q(question_type=QuestionType.TITA)).count()
        cat_gate_source = cat_questions.filter(Q(source__icontains='GATE') | Q(question_type__in=[QuestionType.MSQ, QuestionType.NAT])).count()
        gate_linked_qset = gate_questions.filter(question_set__isnull=False).count()
        cat_wrong_qset = cat_questions.filter(question_set__isnull=False).exclude(question_set__subject__exam=cat_exam).count()

        self.stdout.write(f"\n[3] CROSS-LINKED QUESTION AUDIT:")
        self.stdout.write(f"  • GATE Questions with CAT Source/Type : {gate_cat_source}")
        self.stdout.write(f"  • CAT Questions with GATE Source/Type : {cat_gate_source}")
        self.stdout.write(f"  • GATE Questions linked to QuestionSet: {gate_linked_qset}")
        self.stdout.write(f"  • CAT Questions linked to Non-CAT Set : {cat_wrong_qset}")

        # 4. QuestionSet Isolation Audit
        total_qsets = QuestionSet.objects.count()
        cat_qsets = QuestionSet.objects.filter(subject__exam=cat_exam).count()
        gate_qsets = QuestionSet.objects.filter(subject__exam=gate_exam).count()
        other_qsets = QuestionSet.objects.exclude(subject__exam__in=[gate_exam, cat_exam]).count()

        qset_exam_mismatches = 0
        qset_subject_mismatches = 0
        for qs in QuestionSet.objects.select_related('subject', 'subject__exam').all():
            for q in qs.questions.select_related('subject', 'subject__exam').all():
                if q.subject.exam_id != qs.subject.exam_id:
                    qset_exam_mismatches += 1
                if q.subject_id != qs.subject_id:
                    qset_subject_mismatches += 1

        self.stdout.write(f"\n[4] QUESTIONSET ISOLATION:")
        self.stdout.write(f"  • Total QuestionSets        : {total_qsets}")
        self.stdout.write(f"  • CAT QuestionSets          : {cat_qsets}")
        self.stdout.write(f"  • GATE QuestionSets         : {gate_qsets}")
        self.stdout.write(f"  • Non-Exam QuestionSets     : {other_qsets}")
        self.stdout.write(f"  • QuestionSet-Question Exam Mismatches    : {qset_exam_mismatches}")
        self.stdout.write(f"  • QuestionSet-Question Subject Mismatches : {qset_subject_mismatches}")

        # 5. Subject & Topic Isolation
        gate_subjects = Subject.objects.filter(exam=gate_exam).count()
        cat_subjects = Subject.objects.filter(exam=cat_exam).count()
        other_subjects = Subject.objects.exclude(exam__in=[gate_exam, cat_exam]).count()

        gate_topics = Topic.objects.filter(subject__exam=gate_exam).count()
        cat_topics = Topic.objects.filter(subject__exam=cat_exam).count()
        other_topics = Topic.objects.exclude(subject__exam__in=[gate_exam, cat_exam]).count()

        self.stdout.write(f"\n[5] SUBJECT & TOPIC ISOLATION:")
        self.stdout.write(f"  • GATE Subjects: {gate_subjects}, Topics: {gate_topics}")
        self.stdout.write(f"  • CAT Subjects : {cat_subjects}, Topics: {cat_topics}")
        self.stdout.write(f"  • Other / Orphaned Subjects: {other_subjects}, Topics: {other_topics}")

        # 6. Mock Test Isolation
        mock_tests = MockTest.objects.select_related('exam').all()
        gate_tests = mock_tests.filter(exam=gate_exam).count()
        cat_tests = mock_tests.filter(exam=cat_exam).count()
        other_tests = mock_tests.exclude(exam__in=[gate_exam, cat_exam]).count()

        test_q_mismatches = 0
        for t in mock_tests:
            wrong_qs = t.questions.exclude(subject__exam=t.exam).count()
            if wrong_qs > 0:
                test_q_mismatches += wrong_qs
                self.stdout.write(f"    [FAIL] Test {t.test_id} ({t.exam.code}) has {wrong_qs} cross-exam questions!")

        # Verify CAT FLT tests composition (CAT-FLT-01 through 04)
        cat_flts = MockTest.objects.filter(exam=cat_exam, test_id__startswith='CAT-FLT')
        cat_flt_issues = 0
        for flt in cat_flts:
            c = flt.questions.count()
            non_cat = flt.questions.exclude(subject__exam=cat_exam).count()
            if c != 66 or non_cat > 0:
                cat_flt_issues += 1
                self.stdout.write(f"    [FAIL] {flt.test_id} has count {c} (expected 66) or non-CAT Qs: {non_cat}")

        # Verify GATE FLT tests composition (GATE-FLT-01 through 04)
        gate_flts = MockTest.objects.filter(exam=gate_exam, test_id__startswith='GATE-FLT')
        gate_flt_issues = 0
        for flt in gate_flts:
            c = flt.questions.count()
            non_gate = flt.questions.exclude(subject__exam=gate_exam).count()
            if c != 65 or non_gate > 0:
                gate_flt_issues += 1
                self.stdout.write(f"    [FAIL] {flt.test_id} has count {c} (expected 65) or non-GATE Qs: {non_gate}")

        self.stdout.write(f"\n[6] MOCK TEST ISOLATION:")
        self.stdout.write(f"  • GATE Mock Tests: {gate_tests}")
        self.stdout.write(f"  • CAT Mock Tests : {cat_tests}")
        self.stdout.write(f"  • Other MockTests: {other_tests}")
        self.stdout.write(f"  • Cross-Exam Question Links in MockTests: {test_q_mismatches}")
        self.stdout.write(f"  • CAT FLT (01-04) Issues : {cat_flt_issues}")
        self.stdout.write(f"  • GATE FLT (01-04) Issues: {gate_flt_issues}")

        # 7. Practice Sessions, Bookmarks, Attempts, Responses
        practice_sessions = PracticeSession.objects.select_related('exam').all()
        ps_question_mismatches = 0
        for ps in practice_sessions:
            if ps.session_data and isinstance(ps.session_data, dict):
                q_ids = ps.session_data.get('question_ids', [])
                if q_ids:
                    wrong_qs = Question.objects.filter(id__in=q_ids).exclude(subject__exam=ps.exam).count()
                    if wrong_qs > 0:
                        ps_question_mismatches += wrong_qs

        bookmarks = Bookmark.objects.select_related('question__subject__exam').all()
        bm_orphans = Bookmark.objects.filter(question__isnull=True).count()

        attempts = TestAttempt.objects.select_related('test__exam', 'exam').all()
        attempt_mismatches = 0
        for att in attempts:
            if att.test and att.exam and att.test.exam_id != att.exam_id:
                attempt_mismatches += 1

        responses = TestResponse.objects.select_related('attempt__exam', 'attempt__test__exam', 'question__subject__exam').all()
        response_mismatches = 0
        for r in responses:
            if r.question and r.attempt:
                q_exam = r.question.subject.exam_id if r.question.subject else None
                att_exam = r.attempt.exam_id or (r.attempt.test.exam_id if r.attempt.test else None)
                if q_exam != att_exam:
                    response_mismatches += 1

        self.stdout.write(f"\n[7] PRACTICE, BOOKMARKS & ATTEMPTS ISOLATION:")
        self.stdout.write(f"  • Practice Sessions Count : {practice_sessions.count()}, Q Mismatches: {ps_question_mismatches}")
        self.stdout.write(f"  • Bookmarks Count         : {bookmarks.count()}, Orphaned: {bm_orphans}")
        self.stdout.write(f"  • Test Attempts Count     : {attempts.count()}, Exam Mismatches: {attempt_mismatches}")
        self.stdout.write(f"  • Test Responses Count    : {responses.count()}, Cross-Exam Qs: {response_mismatches}")

        # Check Evaluations
        self.stdout.write(f"\n[8] EVALUATION & SCORING ISOLATION:")
        # Check if any GATE attempt has TITA responses or CAT attempt has MSQ/NAT
        gate_attempts = TestAttempt.objects.filter(exam=gate_exam)
        cat_attempts = TestAttempt.objects.filter(exam=cat_exam)
        gate_tita = TestResponse.objects.filter(attempt__in=gate_attempts, question__question_type=QuestionType.TITA).count()
        cat_msq_nat = TestResponse.objects.filter(attempt__in=cat_attempts, question__question_type__in=[QuestionType.MSQ, QuestionType.NAT]).count()
        self.stdout.write(f"  • GATE Attempts with TITA responses: {gate_tita}")
        self.stdout.write(f"  • CAT Attempts with MSQ/NAT responses: {cat_msq_nat}")

        self.stdout.write("\n" + "=" * 80)
        self.stdout.write("FINAL AUDIT CHECKLIST:")
        self.stdout.write("=" * 80)
        checks = [
            ("1. Question foreign-key integrity (subject & topic)", null_subjects == 0 and null_topics == 0 and topic_subject_mismatch == 0 and other_count == 0),
            ("2. Question exam categorization (GATE vs CAT)", gate_count == 459 and cat_count == 606 and other_count == 0),
            ("3. Cross-linked questions check", gate_cat_source == 0 and cat_gate_source == 0 and gate_linked_qset == 0 and cat_wrong_qset == 0),
            ("4. QuestionSet isolation status", total_qsets == 99 and cat_qsets == 99 and gate_qsets == 0 and qset_exam_mismatches == 0 and qset_subject_mismatches == 0),
            ("5. Subjects and Topics isolation", other_subjects == 0 and other_topics == 0 and gate_subjects == 13 and cat_subjects == 3),
            ("6. Mock Test isolation (test generation & question sets)", test_q_mismatches == 0 and cat_flt_issues == 0 and gate_flt_issues == 0),
            ("7. Practice, bookmarks, attempts & results isolation", ps_question_mismatches == 0 and bm_orphans == 0 and attempt_mismatches == 0 and response_mismatches == 0 and gate_tita == 0 and cat_msq_nat == 0),
            ("8. Database contamination check", other_count == 0 and other_subjects == 0 and other_tests == 0 and other_qsets == 0),
        ]

        all_pass = True
        for name, passed in checks:
            status_str = self.style.SUCCESS("PASS") if passed else self.style.ERROR("FAIL")
            self.stdout.write(f"  • {name:60}: {status_str}")
            if not passed:
                all_pass = False

        self.stdout.write("=" * 80)
        overall_status = self.style.SUCCESS("ALL CHECKS PASSED - 100% ISOLATED") if all_pass else self.style.ERROR("AUDIT FAILED")
        self.stdout.write(f"OVERALL STATUS: {overall_status}")
        self.stdout.write("=" * 80)
