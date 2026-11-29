import json
import re
import os

with open('backend/data/gate_2025_cs1_extracted_raw.txt', 'r', encoding='utf-8') as f:
    raw_text = f.read()

with open('backend/data/gate_2025_cs1_key.json', 'r', encoding='utf-8') as f:
    official_keys = json.load(f)

# Slicing questions
q_pattern = re.compile(r'(?:^|\n)(Q\.\s*([0-9]{1,2}))\b')
matches = list(q_pattern.finditer(raw_text))
found_q = []
for m in matches:
    q_num = int(m.group(2))
    line = raw_text[m.start():raw_text.find('\n', m.start())]
    if 'Carry' in line or 'carry' in line:
        continue
    found_q.append((q_num, m.start()))

found_q.sort(key=lambda x: x[0])

questions_raw = {}
for i in range(len(found_q)):
    q_num, start = found_q[i]
    end = found_q[i+1][1] if i + 1 < len(found_q) else len(raw_text)
    chunk = raw_text[start:end].strip()
    questions_raw[q_num] = chunk

print(f"Total raw chunks sliced: {len(questions_raw)}")
