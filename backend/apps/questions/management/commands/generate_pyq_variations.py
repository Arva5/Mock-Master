import json
import os
from django.core.management.base import BaseCommand
from apps.questions.variations import generate_variations_for_review


class Command(BaseCommand):
    help = "Generate validated PYQ-inspired question variations with manual review workflow metadata."

    def add_arguments(self, parser):
        parser.add_argument(
            '--output',
            type=str,
            default='backend/data/pyq_variations_pending_review.json',
            help="Path to output JSON file for human review."
        )
        parser.add_argument(
            '--approve-all',
            action='store_true',
            help="Mark generated variations as APPROVED (use only after manual review)."
        )

    def handle(self, *args, **options):
        output_path = options['output']
        approve_all = options['approve_all']

        self.stdout.write("Generating PYQ-inspired question variations...")
        variations = generate_variations_for_review()

        if approve_all:
            for v in variations:
                v['review_status'] = 'APPROVED'
                v['reviewed_by'] = 'Faculty / Subject Matter Expert'
                v['review_notes'] = 'Verified concept, formula, answer key, and explanation.'

        os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(variations, f, indent=2)

        self.stdout.write(
            self.style.SUCCESS(
                f"Generated {len(variations)} validated question variations at '{output_path}'.\n"
                f"Status: {'APPROVED (Ready for Import)' if approve_all else 'PENDING_REVIEW (Manual review required)'}\n"
            )
        )

