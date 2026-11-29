import json
import os
import re
from decimal import Decimal, InvalidOperation
from django.core.management.base import BaseCommand, CommandError
from django.core.exceptions import ValidationError
from django.db import transaction
from apps.exams.models import Exam, Subject, Topic
from apps.questions.models import Question, QuestionType, DifficultyLevel


class Command(BaseCommand):
    help = "Reliably import GATE CSE Previous Year Questions (PYQs) and variations with duplicate prevention, official answer key verification, and year-wise organization."

    def add_arguments(self, parser):
        parser.add_argument(
            'json_file',
            type=str,
            help="Path to a JSON file or a directory containing JSON question files."
        )
        parser.add_argument(
            '--exam',
            type=str,
            default='GATE-CSE',
            help="Default exam code to map questions to (default: GATE-CSE)."
        )
        parser.add_argument(
            '--year',
            type=int,
            default=None,
            help="Specify examination year (e.g. 2024) if not defined inside JSON file."
        )
        parser.add_argument(
            '--batch-size',
            type=int,
            default=50,
            help="Batch size for database operations (default: 50)."
        )
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help="Validate data without saving any questions to the database."
        )
        parser.add_argument(
            '--update-answers',
            action='store_true',
            help="Update verified answer keys and explanations when revised official keys are imported."
        )
        parser.add_argument(
            '--no-mock-test',
            action='store_true',
            help="Do not automatically organize imported questions into a year-wise Mock Test."
        )

    def handle(self, *args, **options):
        input_path = options['json_file']
        default_exam_code = options['exam'].strip().upper()
        batch_size = max(1, options['batch_size'])
        dry_run = options['dry_run']
        default_year = options['year']
        update_answers = options['update_answers']
        no_mock_test = options['no_mock_test']

        if not os.path.exists(input_path):
            raise CommandError(f"Path not found: {input_path}")

        files_to_process = []
        if os.path.isdir(input_path):
            for fname in sorted(os.listdir(input_path)):
                if fname.lower().endswith('.json'):
                    files_to_process.append(os.path.join(input_path, fname))
            if not files_to_process:
                raise CommandError(f"No JSON files found in directory '{input_path}'.")
        else:
            files_to_process = [input_path]

        self.stdout.write(
            self.style.NOTICE(
                f"\nStarting question import for {len(files_to_process)} file(s)...\n"
                f"Mode: {'DRY RUN (no changes will be saved)' if dry_run else 'LIVE COMMIT'}\n"
                f"Update Revised Keys: {update_answers}\n"
                f"Batch size: {batch_size}\n"
            )
        )

        total_evaluated_all = 0
        total_success_all = 0
        total_updated_all = 0
        total_skipped_all = 0
        total_failed_all = 0
        all_error_details = []

        exam_cache = {}
        subject_cache = {}
        topic_cache = {}

        try:
            with transaction.atomic():
                for file_path in files_to_process:
                    try:
                        with open(file_path, 'r', encoding='utf-8') as f:
                            data = json.load(f)
                    except Exception as e:
                        all_error_details.append(f"[{os.path.basename(file_path)}] Failed to parse JSON: {e}")
                        total_failed_all += 1
                        continue

                    # Support root dict or list
                    file_year = default_year
                    file_title = None
                    file_test_id = None
                    if isinstance(data, dict):
                        file_exam_code = data.get('exam', default_exam_code)
                        file_year = data.get('year', default_year)
                        file_title = data.get('paper_title') or data.get('title')
                        file_test_id = data.get('test_id')
                        raw_questions = data.get('questions', data.get('results', []))
                    elif isinstance(data, list):
                        file_exam_code = default_exam_code
                        raw_questions = data
                        # Infer year from filename if present (e.g. gate_cse_2024.json)
                        m = re.search(r'\b(20\d{2})\b', os.path.basename(file_path))
                        if m and not file_year:
                            file_year = int(m.group(1))
                    else:
                        all_error_details.append(f"[{os.path.basename(file_path)}] Invalid JSON structure.")
                        total_failed_all += 1
                        continue

                    file_exam_code = str(file_exam_code).strip().upper()
                    if file_exam_code not in exam_cache:
                        exam = Exam.objects.filter(code__iexact=file_exam_code).first()
                        if not exam:
                            exam = Exam.objects.create(
                                name="Graduate Aptitude Test in Engineering - CSE" if file_exam_code == 'GATE-CSE' else f"{file_exam_code} Examination",
                                code=file_exam_code,
                                description=f"Standardized test syllabus for {file_exam_code}."
                            )
                        exam_cache[file_exam_code] = exam
                    exam = exam_cache[file_exam_code]

                    # Resolve or create year-wise Mock Test if requested
                    mock_test = None
                    if not no_mock_test and (file_year or file_test_id):
                        from apps.tests.models import MockTest
                        test_id = file_test_id or f"{exam.code}-{file_year}"
                        test_title = file_title or f"{exam.name} ({file_year}) Official Question Paper"
                        mock_test, _ = MockTest.objects.get_or_create(
                            exam=exam,
                            test_id=test_id,
                            defaults={
                                'title': test_title,
                                'duration_mins': 180,
                                'total_questions': len(raw_questions),
                                'total_marks': Decimal('100.00'),
                                'test_type': 'Full-Length',
                                'difficulty': 'Moderate to Hard',
                                'overview': f"Official {exam.code} {file_year} examination paper.",
                                'marking_scheme': "1-Mark MCQs: +1.00 / -0.33. 2-Mark MCQs: +2.00 / -0.66. NAT/MSQ: no negative marking.",
                                'is_active': True,
                            }
                        )

                    batch = []
                    for index, item in enumerate(raw_questions, start=1):
                        total_evaluated_all += 1
                        record_id = item.get('id') or f"{os.path.basename(file_path)} #{index}"

                        # Handle variation review workflow
                        if item.get('is_variation', False):
                            review_status = str(item.get('review_status', '')).strip().upper()
                            var_id = item.get('variation_id', record_id)
                            if review_status != 'APPROVED':
                                total_skipped_all += 1
                                all_error_details.append(
                                    f"[{var_id}] Skipped variation: Review status is '{review_status}'. Manual review approval required before import."
                                )
                                continue
                            item = item.get('question', item)
                            record_id = var_id

                        # Subject
                        subject_name = item.get('subject')
                        if not subject_name or not str(subject_name).strip():
                            total_failed_all += 1
                            all_error_details.append(f"[{record_id}] Missing required field 'subject'.")
                            continue
                        subject_name = str(subject_name).strip()
                        sub_cache_key = (exam.code, subject_name.lower())
                        if sub_cache_key not in subject_cache:
                            subject = Subject.objects.filter(exam=exam, name__iexact=subject_name).first()
                            if not subject:
                                subject = Subject.objects.create(exam=exam, name=subject_name)
                            subject_cache[sub_cache_key] = subject
                        subject = subject_cache[sub_cache_key]

                        # Topic
                        topic_name = item.get('topic')
                        if not topic_name or not str(topic_name).strip():
                            total_failed_all += 1
                            all_error_details.append(f"[{record_id}] Missing required field 'topic'.")
                            continue
                        topic_name = str(topic_name).strip()
                        top_cache_key = (subject.id, topic_name.lower())
                        if top_cache_key not in topic_cache:
                            topic = Topic.objects.filter(subject=subject, name__iexact=topic_name).first()
                            if not topic:
                                topic = Topic.objects.create(subject=subject, name=topic_name)
                            topic_cache[top_cache_key] = topic
                        topic = topic_cache[top_cache_key]

                        # Question text
                        q_text = item.get('question_text') or item.get('text')
                        if not q_text or not str(q_text).strip():
                            total_failed_all += 1
                            all_error_details.append(f"[{record_id}] Missing required field 'question_text'.")
                            continue
                        q_text = str(q_text).strip()

                        # Question Type
                        q_type = str(item.get('question_type') or item.get('type') or 'MCQ').strip().upper()
                        if q_type not in QuestionType.values:
                            total_failed_all += 1
                            all_error_details.append(f"[{record_id}] Invalid question_type '{q_type}'.")
                            continue

                        options_data = item.get('options', [])
                        correct_answer = item.get('correct_answer')
                        if correct_answer is None:
                            total_failed_all += 1
                            all_error_details.append(f"[{record_id}] Missing required field 'correct_answer'.")
                            continue

                        # Check existing question
                        existing_q = Question.objects.filter(subject=subject, question_text=q_text).first()
                        if existing_q:
                            if mock_test:
                                mock_test.questions.add(existing_q)

                            # Check for official answer key discrepancy
                            norm_incoming = str(correct_answer).strip().upper()
                            norm_existing = str(existing_q.correct_answer).strip().upper()

                            if norm_incoming != norm_existing:
                                if update_answers:
                                    existing_q.correct_answer = correct_answer
                                    if item.get('explanation'):
                                        existing_q.explanation = str(item['explanation']).strip()
                                    existing_q.save()
                                    total_updated_all += 1
                                else:
                                    all_error_details.append(
                                        f"[{record_id}] Discrepancy detected: incoming official answer '{correct_answer}' differs from verified database answer '{existing_q.correct_answer}'. Flagged for manual review (use --update-answers to apply)."
                                    )
                                    total_skipped_all += 1
                            else:
                                total_skipped_all += 1
                            continue

                        # Marks & Negative Marking
                        try:
                            marks = Decimal(str(item.get('marks', '1.00')))
                        except (InvalidOperation, TypeError, ValueError):
                            total_failed_all += 1
                            all_error_details.append(f"[{record_id}] Invalid marks value: {item.get('marks')}")
                            continue

                        try:
                            negative_marking = Decimal(str(item.get('negative_marking', '0.00')))
                        except (InvalidOperation, TypeError, ValueError):
                            total_failed_all += 1
                            all_error_details.append(f"[{record_id}] Invalid negative_marking value: {item.get('negative_marking')}")
                            continue

                        raw_diff = str(item.get('difficulty') or DifficultyLevel.MEDIUM).strip().upper()
                        if raw_diff in ('MODERATE', 'MED'):
                            difficulty = DifficultyLevel.MEDIUM
                        elif raw_diff in DifficultyLevel.values:
                            difficulty = raw_diff
                        else:
                            difficulty = DifficultyLevel.MEDIUM

                        explanation = str(item.get('explanation', '') or '').strip()

                        question = Question(
                            subject=subject,
                            topic=topic,
                            question_text=q_text,
                            question_type=q_type,
                            options=options_data,
                            correct_answer=correct_answer,
                            explanation=explanation,
                            difficulty=difficulty,
                            marks=marks,
                            negative_marking=negative_marking,
                            is_active=item.get('is_active', True)
                        )

                        try:
                            question.full_clean()
                        except ValidationError as ve:
                            total_failed_all += 1
                            all_error_details.append(f"[{record_id}] Validation error: {ve.message_dict if hasattr(ve, 'message_dict') else ve}")
                            continue
                        except Exception as ex:
                            total_failed_all += 1
                            all_error_details.append(f"[{record_id}] Unexpected error during validation: {ex}")
                            continue

                        batch.append(question)

                        if len(batch) >= batch_size:
                            for q in batch:
                                q.save()
                                if mock_test:
                                    mock_test.questions.add(q)
                            total_success_all += len(batch)
                            batch = []

                    if batch:
                        for q in batch:
                            q.save()
                            if mock_test:
                                mock_test.questions.add(q)
                        total_success_all += len(batch)
                        batch = []

                    # Update mock test total question count
                    if mock_test and not dry_run:
                        mock_test.total_questions = mock_test.questions.count()
                        mock_test.total_marks = sum(q.marks for q in mock_test.questions.all())
                        mock_test.save()

                if dry_run:
                    transaction.set_rollback(True)

        except Exception as e:
            if not dry_run:
                raise CommandError(f"Transaction aborted during question import: {e}")

        # Summary Display
        self.stdout.write("=" * 60)
        self.stdout.write(self.style.SUCCESS("GATE CSE PYQ IMPORT SUMMARY"))
        self.stdout.write("-" * 60)
        self.stdout.write(f"Total Evaluated       : {total_evaluated_all}")
        self.stdout.write(self.style.SUCCESS(f"Successfully Imported : {total_success_all}"))
        self.stdout.write(self.style.NOTICE(f"Updated (Revised Keys): {total_updated_all}"))
        self.stdout.write(self.style.WARNING(f"Skipped (Duplicates)  : {total_skipped_all}"))
        self.stdout.write(
            self.style.ERROR(f"Failed (Errors)       : {total_failed_all}") if total_failed_all else "Failed (Errors)       : 0"
        )
        self.stdout.write("=" * 60)

        if all_error_details:
            self.stdout.write(self.style.ERROR("\nDetailed Discrepancies and Error Messages:"))
            for err in all_error_details:
                self.stdout.write(self.style.ERROR(f"  • {err}"))
            self.stdout.write("")
