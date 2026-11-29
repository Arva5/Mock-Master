import json
import re

with open('backend/data/gate_2025_cs1_extracted_raw.txt', 'r', encoding='utf-8') as f:
    text = f.read()

with open('backend/data/gate_2025_cs1_key.json', 'r', encoding='utf-8') as f:
    keys = json.load(f)

q_pattern = re.compile(r'(?:^|\n)(Q\.\s*([0-9]{1,2}))\b')
matches = list(q_pattern.finditer(text))
found_q = []
for m in matches:
    q_num = int(m.group(2))
    line = text[m.start():text.find('\n', m.start())]
    if 'Carry' in line or 'carry' in line:
        continue
    found_q.append((q_num, m.start()))

found_q.sort(key=lambda x: x[0])

questions = {}
for i in range(len(found_q)):
    q_num, start = found_q[i]
    end = found_q[i+1][1] if i + 1 < len(found_q) else len(text)
    chunk = text[start:end].strip()
    questions[q_num] = chunk

for q_num in range(1, 66):
    k = keys[str(q_num)]
    first_lines = ' '.join(questions[q_num].split()[:12])
    print(f"Q{q_num:02d} [{k['sec']} | {k['type']} | {k['marks']}M | Key: {k['ans']}]: {first_lines}")
