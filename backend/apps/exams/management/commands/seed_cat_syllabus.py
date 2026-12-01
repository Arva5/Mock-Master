from django.core.management.base import BaseCommand
from apps.exams.models import Exam, Subject, Topic

CAT_SYLLABUS = {
    'VARC': {
        'name': 'Verbal Ability & Reading Comprehension',
        'code': 'VARC',
        'order': 1,
        'description': 'Reading comprehension passages, paragraph summary, sentence placement, para jumbles, and critical reasoning.',
        'topics': [
            'Reading Comprehension',
            'Para Jumbles',
            'Para Summary',
            'Sentence Placement',
            'Odd Sentence Out',
            'Critical Reasoning',
        ]
    },
    'DILR': {
        'name': 'Data Interpretation & Logical Reasoning',
        'code': 'DILR',
        'order': 2,
        'description': 'Caselets, data tables, graphs, logical puzzles, tournaments, grouping, and arrangements.',
        'topics': [
            'Tables & Caselets',
            'Charts & Graphs',
            'Seating Arrangement',
            'Games & Tournaments',
            'Networks & Scheduling',
            'Logical Puzzles & Truth-Liar',
            'Matrix & Grid Reasoning',
        ]
    },
    'QA': {
        'name': 'Quantitative Ability',
        'code': 'QA',
        'order': 3,
        'description': 'Arithmetic, algebra, geometry, number systems, and modern mathematics.',
        'topics': [
            'Arithmetic',
            'Algebra',
            'Geometry & Mensuration',
            'Number Systems',
            'Modern Math & Permutations',
            'Progressions & Series',
            'Functions & Graphs',
        ]
    }
}


class Command(BaseCommand):
    help = 'Seeds CAT exam, its 3 subjects (VARC, DILR, QA), and comprehensive topics.'

    def handle(self, *args, **options):
        self.stdout.write("Seeding syllabus for Common Admission Test (CAT)...")

        cat_exam, created = Exam.objects.get_or_create(
            code='CAT',
            defaults={
                'name': 'Common Admission Test',
                'description': 'National-level entrance exam for top MBA/PGDM programs in India.',
                'is_active': True,
            }
        )
        if created:
            self.stdout.write(self.style.SUCCESS("Created Exam: Common Admission Test (CAT)"))
        else:
            self.stdout.write("Exam CAT already exists.")

        subj_count = 0
        topic_count = 0

        for subj_code, subj_data in CAT_SYLLABUS.items():
            subject, _ = Subject.objects.get_or_create(
                exam=cat_exam,
                code=subj_code,
                defaults={
                    'name': subj_data['name'],
                    'order': subj_data['order'],
                    'description': subj_data['description'],
                    'is_active': True,
                }
            )
            subj_count += 1

            for t_idx, topic_name in enumerate(subj_data['topics']):
                Topic.objects.get_or_create(
                    subject=subject,
                    name=topic_name,
                    defaults={
                        'order': t_idx + 1,
                        'is_active': True,
                    }
                )
                topic_count += 1

        self.stdout.write(self.style.SUCCESS(
            f"Successfully seeded CAT syllabus: {subj_count} subjects, {topic_count} topics."
        ))
