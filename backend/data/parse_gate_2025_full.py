import json
import re
import os
import pymupdf

doc = pymupdf.open('pyq_import/2025/GATE_2025_CS1_Question_Paper.pdf.pdf')

with open('backend/data/gate_2025_cs1_key.json', 'r', encoding='utf-8') as f:
    official_keys = json.load(f)

# Combine full document text with clear page markers
full_text = ""
for i, page in enumerate(doc):
    txt = page.get_text()
    # Strip running headers and footers
    lines = []
    for line in txt.split('\n'):
        line_clean = line.strip()
        if not line_clean:
            continue
        if "Computer Science and Information Technology" in line_clean:
            continue
        if "Organising Institute: IIT Roorkee" in line_clean or "Page " in line_clean and " of 64" in line_clean:
            continue
        if re.search(r'Q\.\d+\s*–\s*Q\.\d+\s*Carry (ONE|TWO) marks? Each', line_clean, re.IGNORECASE):
            continue
        lines.append(line)
    full_text += "\n" + "\n".join(lines)

# Split into individual questions using Q.<num>
q_pattern = re.compile(r'(?:^|\n)\s*Q\.(\d{1,2})\b')
matches = list(q_pattern.finditer(full_text))

# Filter out duplicate or section headers
clean_matches = []
seen_nums = set()
for m in matches:
    q_num = int(m.group(1))
    if q_num not in seen_nums and 1 <= q_num <= 65:
        seen_nums.add(q_num)
        clean_matches.append((q_num, m.start()))

clean_matches.sort(key=lambda x: x[0])
print(f"Total question boundaries identified: {len(clean_matches)}")

raw_chunks = {}
for i in range(len(clean_matches)):
    q_num, start_idx = clean_matches[i]
    end_idx = clean_matches[i+1][1] if i + 1 < len(clean_matches) else len(full_text)
    raw_chunks[q_num] = full_text[start_idx:end_idx].strip()

# Verification
print(f"Questions sliced: {sorted(raw_chunks.keys())}")
