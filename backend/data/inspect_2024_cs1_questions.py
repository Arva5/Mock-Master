import json
import re

with open('backend/data/gate_2024_cs1_extracted_raw.txt', 'r', encoding='utf-8') as f:
    raw_text = f.read()

with open('backend/data/gate_2024_cs1_key.json', 'r', encoding='utf-8') as f:
    official_keys = json.load(f)

lines = []
for line in raw_text.split('\n'):
    line_clean = line.strip()
    if not line_clean:
        continue
    if 'Computer Science and Information Technology' in line_clean:
        continue
    if 'Organizing Institute:' in line_clean or ('Page ' in line_clean and 'of 36' in line_clean):
        continue
    if 'General Aptitude (GA)' in line_clean:
        continue
    if re.search(r'Q\.\d+\s*–\s*Q\.\d+\s*Carry (ONE|TWO) marks? Each', line_clean, re.IGNORECASE):
        continue
    if line_clean.startswith('=== PAGE'):
        continue
    lines.append(line)

cleaned_doc = '\n'.join(lines)

q_pattern = re.compile(r'(?:^|\n)\s*Q\.(\d{1,2})\b')
matches = list(q_pattern.finditer(cleaned_doc))

clean_matches = []
seen_nums = set()
for m in matches:
    q_num = int(m.group(1))
    if q_num not in seen_nums and 1 <= q_num <= 65:
        seen_nums.add(q_num)
        clean_matches.append((q_num, m.start()))

clean_matches.sort(key=lambda x: x[0])

raw_chunks = {}
for i in range(len(clean_matches)):
    q_num, start_idx = clean_matches[i]
    end_idx = clean_matches[i+1][1] if i + 1 < len(clean_matches) else len(cleaned_doc)
    raw_chunks[q_num] = cleaned_doc[start_idx:end_idx].strip()

for q_num in range(1, 66):
    k = official_keys[str(q_num)]
    first_lines = ' '.join(raw_chunks[q_num].split()[:14])
    print(f"Q{q_num:02d} [{k['sec']} | {k['type']} | {k['marks']}M | Key: {k['ans']}]: {first_lines}")
