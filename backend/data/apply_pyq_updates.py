import os
import sys
import json
import re
import django

# Setup Django environment
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from apps.questions.models import Question

def update_questions():
    json_path = os.path.join(os.path.dirname(__file__), 'pyq', 'gate_cse_2021_cs1.json')
    with open(json_path, 'r', encoding='utf-8') as f:
        payload = json.load(f)

    questions_data = payload['questions']
    qs = list(Question.objects.filter(id__gte=395, id__lte=459).order_by('id'))
    print(f"Found {len(qs)} questions to update (IDs 395 to 459). JSON has {len(questions_data)} items.")

    updated_count = 0
    for q, item in zip(qs, questions_data):
        q.question_text = item['question_text']
        q.options = item.get('options', [])
        q.explanation = item.get('explanation', '')
        q.save(update_fields=['question_text', 'options', 'explanation'])
        updated_count += 1

    print(f"Successfully saved {updated_count} questions.")

    # Clean 2022 Q55 (ID 384)
    q384 = Question.objects.filter(id=384).first()
    if q384 and 'gate_2022_cs1_q55.png' in q384.question_text:
        q384.question_text = re.sub(r'!\[.*?\]\(/pyq/2022/gate_2022_cs1_q55\.png\)\n*', '', q384.question_text).strip()
        q384.save(update_fields=['question_text'])
        print("Cleaned Q384 (2022 Q55).")

    # Verify
    referral_count = Question.objects.filter(question_text__contains='Refer to the question statement').count()
    print(f"Questions remaining with 'Refer to the question statement': {referral_count}")

    # Check sample updated question
    sample = Question.objects.get(id=395)
    print("Sample Q395 text:")
    print(sample.question_text[:120])
    print("Sample Q395 options:")
    print(sample.options)

if __name__ == '__main__':
    update_questions()
