import os
import sys
import re
import fitz
from decimal import Decimal

# Setup Django environment
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
import django
django.setup()

from apps.exams.models import Exam, Subject, Topic
from apps.questions.models import Question, QuestionSet, QuestionType, VerificationStatus, DifficultyLevel
from django.db import transaction

IMAGE_BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'frontend', 'public', 'pyq', 'cat'))
os.makedirs(IMAGE_BASE_DIR, exist_ok=True)

VA_PATTERNS = [
    'there is a sentence that is missing',
    'the given sentence is missing',
    'passage given below is followed by four alternate summaries',
    'passage given below is followed by four summaries',
    'options below best summarises',
    'five jumbled',
    'four sentences (labelled',
    'five sentences (labelled',
]

def is_va_question(text):
    t_lower = text.lower()
    return any(p in t_lower for p in VA_PATTERNS)

def get_or_classify_topic(subject, text, is_rc=False, is_dilr=False):
    t_name = None
    text_lower = text.lower()
    
    if subject.code == 'VARC':
        if is_rc:
            t_name = 'Reading Comprehension'
        elif 'jumble' in text_lower:
            t_name = 'Para Jumbles'
        elif 'summar' in text_lower or 'gist' in text_lower:
            t_name = 'Para Summary'
        elif 'missing in the paragraph' in text_lower or 'would best fit' in text_lower or 'sentence placement' in text_lower or 'given sentence is missing' in text_lower:
            t_name = 'Sentence Placement'
        elif 'odd' in text_lower:
            t_name = 'Odd Sentence Out'
        else:
            t_name = 'Critical Reasoning'
            
    elif subject.code == 'DILR':
        if 'tournament' in text_lower or 'match' in text_lower or 'game' in text_lower or 'round' in text_lower:
            t_name = 'Games & Tournaments'
        elif 'chart' in text_lower or 'graph' in text_lower or 'plot' in text_lower or 'share price' in text_lower:
            t_name = 'Charts & Graphs'
        elif 'chair' in text_lower or 'seat' in text_lower or 'row' in text_lower or 'circle' in text_lower:
            t_name = 'Seating Arrangement'
        elif 'schedul' in text_lower or 'train' in text_lower or 'station' in text_lower or 'network' in text_lower or 'route' in text_lower:
            t_name = 'Networks & Scheduling'
        elif 'truth' in text_lower or 'liar' in text_lower or 'statement' in text_lower:
            t_name = 'Logical Puzzles & Truth-Liar'
        else:
            t_name = 'Tables & Caselets'
            
    elif subject.code == 'QA':
        if any(w in text_lower for w in ['circle', 'triangle', 'rectangle', 'rhombus', 'radius', 'area', 'perimeter', 'geometry', 'angle', 'inscribed', 'sphere']):
            t_name = 'Geometry & Mensuration'
        elif any(w in text_lower for w in ['arithmetic progression', 'geometric progression', 'ap', 'gp', 'progression', 'series']):
            t_name = 'Progressions & Series'
        elif any(w in text_lower for w in ['interest', 'compounded', 'investment', 'profit', 'loss', 'discount', 'speed', 'time', 'work', 'days', 'ratio', 'percentage', 'average', 'solution', 'litres', 'cost']):
            t_name = 'Arithmetic'
        elif any(w in text_lower for w in ['equation', 'roots', 'polynomial', 'quadratic', 'inequality', 'function', 'f(x)']):
            t_name = 'Algebra'
        elif any(w in text_lower for w in ['integer', 'natural number', 'prime', 'divisible', 'remainder', 'digits']):
            t_name = 'Number Systems'
        elif any(w in text_lower for w in ['permutation', 'combination', 'probability', 'ways']):
            t_name = 'Modern Math & Permutations'
        else:
            t_name = 'Arithmetic'

    if t_name:
        return Topic.objects.filter(subject=subject, name__iexact=t_name).first()
    return None


def parse_2024_2025_ans_key(doc, year):
    ans_map = {}
    curr_sec = None
    for pno in range(len(doc)-3, len(doc)):
        lines = [l.strip() for l in doc[pno].get_text().split('\n') if l.strip()]
        i = 0
        while i < len(lines):
            line = lines[i]
            if re.search(r'Section\s+III\b', line):
                curr_sec = 'QA'
            elif re.search(r'Section\s+II\b', line):
                curr_sec = 'DILR'
            elif re.search(r'Section\s+I\b', line):
                curr_sec = 'VARC'
            elif line == 'Q.No':
                i += 1
                q_nums = []
                while i < len(lines) and lines[i].isdigit():
                    q_nums.append(int(lines[i]))
                    i += 1
                if i < len(lines) and lines[i] == 'Ans':
                    i += 1
                    for qn in q_nums:
                        if i < len(lines):
                            ans_val = lines[i]
                            if year == 2025 and ans_val in ['1', '2', '3', '4']:
                                ans_val = {'1': 'A', '2': 'B', '3': 'C', '4': 'D'}[ans_val]
                            ans_map[(curr_sec, qn)] = ans_val
                            i += 1
                    continue
            i += 1
    return ans_map


def import_2024_2025(pdf_path, year, slot, cat_exam, subjects_map):
    doc = fitz.open(pdf_path)
    ans_map = parse_2024_2025_ans_key(doc, year)
    slot_img_dir = os.path.join(IMAGE_BASE_DIR, str(year))
    os.makedirs(slot_img_dir, exist_ok=True)
    
    extracted = 0
    verified = 0
    imported = 0
    skipped = 0
    flagged = 0

    curr_sec = 'VARC'
    curr_set_obj = None
    curr_set_end_qn = None
    set_q_counter = 0
    rc_count = 0
    dilr_count = 0

    for pno in range(1, len(doc)):
        page = doc[pno]
        raw_blocks = page.get_text('blocks')
        raw_blocks = sorted(raw_blocks, key=lambda b: b[1])

        blocks = []
        for b in raw_blocks:
            if 'Answer Key' in b[4] and b[1] > 150:
                break
            blocks.append(b)

        i = 0
        while i < len(blocks):
            b = blocks[i]
            text = b[4].strip()

            if re.search(r'Section\s+III\b', text):
                curr_sec = 'QA'
                curr_set_obj = None
                curr_set_end_qn = None
                i += 1
                continue
            elif re.search(r'Section\s+II\b', text):
                curr_sec = 'DILR'
                curr_set_obj = None
                curr_set_end_qn = None
                i += 1
                continue
            elif re.search(r'Section\s+I\b', text):
                curr_sec = 'VARC'
                curr_set_obj = None
                curr_set_end_qn = None
                i += 1
                continue

            if 'READ THE PASSAGE' in text.upper():
                rc_count += 1
                curr_set_obj = None
                curr_set_end_qn = None
                set_q_counter = 0
                passage_lines = []
                j = i + 1
                while j < len(blocks):
                    b2 = blocks[j]
                    t2 = b2[4].strip()
                    if b2[0] < 40 and re.match(r'^\d{1,2}\.', t2):
                        break
                    if not ('aglasem' in t2.lower() or ('slot' in t2.lower() and 'cat' in t2.lower())):
                        passage_lines.append(t2)
                    j += 1
                i = j
                passage_text = '\n\n'.join(passage_lines).strip()
                subj = subjects_map['VARC']
                curr_set_obj, _ = QuestionSet.objects.get_or_create(
                    subject=subj,
                    year=year,
                    slot=slot,
                    title=f"CAT {year} Slot {slot} - Reading Comprehension {rc_count}",
                    defaults={
                        'content': passage_text,
                        'set_type': 'RC',
                        'source': f"CAT {year} Slot {slot}",
                        'verification_status': VerificationStatus.VERIFIED
                    }
                )
                continue

            if 'QUESTION NUMBERS' in text.upper():
                dilr_count += 1
                curr_set_obj = None
                curr_set_end_qn = None
                set_q_counter = 0

                # Extract range: QUESTION NUMBERS X TO Y
                m_range = re.search(r'QUESTION\s+NUMBERS\s+(\d+)\s+TO\s+(\d+)', text.upper())
                if m_range:
                    curr_set_end_qn = int(m_range.group(2))

                caselet_lines = []
                j = i + 1
                while j < len(blocks):
                    b2 = blocks[j]
                    t2 = b2[4].strip()
                    if b2[0] < 40 and re.match(r'^\d{1,2}\.', t2):
                        break
                    if not ('aglasem' in t2.lower() or ('slot' in t2.lower() and 'cat' in t2.lower())):
                        caselet_lines.append(t2)
                    j += 1
                i = j
                caselet_text = '\n\n'.join(caselet_lines).strip()

                img_md = ""
                for img in page.get_images():
                    xref = img[0]
                    pix = fitz.Pixmap(doc, xref)
                    if pix.width > 60 and pix.height > 60:
                        img_filename = f"s{slot}_p{pno+1}_xref{xref}.png"
                        img_path = os.path.join(slot_img_dir, img_filename)
                        if not os.path.exists(img_path):
                            pix.save(img_path)
                        img_md += f"\n\n![Diagram](/pyq/cat/{year}/{img_filename})\n\n"

                full_content = (caselet_text + img_md).strip()
                subj = subjects_map['DILR']
                curr_set_obj, _ = QuestionSet.objects.get_or_create(
                    subject=subj,
                    year=year,
                    slot=slot,
                    title=f"CAT {year} Slot {slot} - DILR Set {dilr_count}",
                    defaults={
                        'content': full_content,
                        'set_type': 'DILR',
                        'source': f"CAT {year} Slot {slot}",
                        'verification_status': VerificationStatus.VERIFIED
                    }
                )
                continue

            # Question start
            if b[0] < 40 and re.match(r'^\d{1,2}\.', text):
                extracted += 1
                qn = int(re.match(r'^\d{1,2}\.', text).group(0)[:-1])
                y_start = b[1]

                y_end = 800.0
                for k in range(i + 1, len(blocks)):
                    bk = blocks[k]
                    tk = bk[4].strip()
                    if bk[0] < 40 and re.match(r'^\d{1,2}\.', tk):
                        y_end = bk[1]
                        break
                    if 'READ THE PASSAGE' in tk.upper() or 'QUESTION NUMBERS' in tk.upper() or 'Section ' in tk:
                        y_end = bk[1]
                        break

                corr = ans_map.get((curr_sec, qn))
                if corr is None:
                    flagged += 1
                    i += 1
                    continue
                verified += 1

                is_tita = (str(corr) not in ['A', 'B', 'C', 'D'])

                words = page.get_text('words')
                q_words = [w for w in words if y_start <= w[1] < y_end and w[3] < 810]
                q_words = [w for w in q_words if not ('aglasem' in w[4].lower() or ('slot' in w[4].lower() and 'cat' in w[4].lower()))]

                statement_words = []
                opt_A, opt_B, opt_C, opt_D = [], [], [], []

                if is_tita:
                    statement_words = q_words
                else:
                    left_words = [w for w in q_words if w[0] < 315]
                    right_words = [w for w in q_words if w[0] >= 315]

                    opt1_label = '1.' if year == 2025 else 'A.'
                    opt2_label = '2.' if year == 2025 else 'B.'
                    opt3_label = '3.' if year == 2025 else 'C.'
                    opt4_label = '4.' if year == 2025 else 'D.'

                    has_left_a = any(w[4] == opt1_label for w in left_words)
                    has_left_c = any(w[4] == opt3_label for w in left_words)
                    has_right_b = any(w[4] == opt2_label for w in right_words)
                    has_right_d = any(w[4] == opt4_label for w in right_words)

                    if has_left_a and has_right_b:
                        y_A = min(w[1] for w in left_words if w[4] == opt1_label)
                        y_B = min(w[1] for w in right_words if w[4] == opt2_label)
                        opt_start_y = min(y_A, y_B) - 10

                        statement_words = [w for w in q_words if w[1] < opt_start_y]

                        if has_left_c and has_right_d:
                            y_C = min(w[1] for w in left_words if w[4] == opt3_label)
                            y_D = min(w[1] for w in right_words if w[4] == opt4_label)

                            split_y_left = (y_A + y_C) / 2
                            split_y_right = (y_B + y_D) / 2

                            opt_A = [w for w in left_words if opt_start_y <= w[1] < split_y_left and w[4] != opt1_label]
                            opt_C = [w for w in left_words if w[1] >= split_y_left and w[4] != opt3_label]
                            opt_B = [w for w in right_words if opt_start_y <= w[1] < split_y_right and w[4] != opt2_label]
                            opt_D = [w for w in right_words if w[1] >= split_y_right and w[4] != opt4_label]
                        else:
                            opt_A = [w for w in left_words if w[1] >= opt_start_y and w[4] != opt1_label]
                            opt_B = [w for w in right_words if w[1] >= opt_start_y and w[4] != opt2_label]
                    else:
                        all_sorted = sorted(q_words, key=lambda w: (round(w[1] / 8), w[0]))
                        labels_found = [w for w in all_sorted if w[4] in [opt1_label, opt2_label, opt3_label, opt4_label]]
                        if len(labels_found) >= 2:
                            opt_start_y = labels_found[0][1] - 8
                            statement_words = [w for w in q_words if w[1] < opt_start_y]
                            curr_opt = None
                            for w in all_sorted:
                                if w[1] >= opt_start_y:
                                    if w[4] == opt1_label: curr_opt = opt_A
                                    elif w[4] == opt2_label: curr_opt = opt_B
                                    elif w[4] == opt3_label: curr_opt = opt_C
                                    elif w[4] == opt4_label: curr_opt = opt_D
                                    elif curr_opt is not None: curr_opt.append(w)
                        else:
                            statement_words = q_words

                q_text = ' '.join(w[4] for w in statement_words)
                q_text = re.sub(r'^\d{1,2}\.\s*', '', q_text).strip()

                options_data = []
                if not is_tita:
                    text_A = ' '.join(w[4] for w in opt_A).strip()
                    text_B = ' '.join(w[4] for w in opt_B).strip()
                    text_C = ' '.join(w[4] for w in opt_C).strip()
                    text_D = ' '.join(w[4] for w in opt_D).strip()

                    fn_a = f"s{slot}_q{qn}_opt_A.png"
                    fn_b = f"s{slot}_q{qn}_opt_B.png"
                    fn_c = f"s{slot}_q{qn}_opt_C.png"
                    fn_d = f"s{slot}_q{qn}_opt_D.png"

                    if not (text_A and text_B and text_C and text_D):
                        if y_end > y_start + 40:
                            mid_y = y_start + (y_end - y_start) * 0.5
                            top_y = y_start + (y_end - y_start) * 0.2
                            rect_a = fitz.Rect(80, top_y, 315, mid_y)
                            rect_b = fitz.Rect(335, top_y, 560, mid_y)
                            rect_c = fitz.Rect(80, mid_y, 315, y_end)
                            rect_d = fitz.Rect(335, mid_y, 560, y_end)

                            for r, fn in [(rect_a, fn_a), (rect_b, fn_b), (rect_c, fn_c), (rect_d, fn_d)]:
                                if r.width > 10 and r.height > 10:
                                    try:
                                        pix = page.get_pixmap(clip=r, dpi=150)
                                        if pix.width > 0 and pix.height > 0:
                                            pix.save(os.path.join(slot_img_dir, fn))
                                    except Exception:
                                        pass

                        options_data = [
                            {'id': 'A', 'text': text_A or (f"![Option A](/pyq/cat/{year}/{fn_a})" if os.path.exists(os.path.join(slot_img_dir, fn_a)) else "Option A")},
                            {'id': 'B', 'text': text_B or (f"![Option B](/pyq/cat/{year}/{fn_b})" if os.path.exists(os.path.join(slot_img_dir, fn_b)) else "Option B")},
                            {'id': 'C', 'text': text_C or (f"![Option C](/pyq/cat/{year}/{fn_c})" if os.path.exists(os.path.join(slot_img_dir, fn_c)) else "Option C")},
                            {'id': 'D', 'text': text_D or (f"![Option D](/pyq/cat/{year}/{fn_d})" if os.path.exists(os.path.join(slot_img_dir, fn_d)) else "Option D")},
                        ]
                    else:
                        options_data = [
                            {'id': 'A', 'text': text_A},
                            {'id': 'B', 'text': text_B},
                            {'id': 'C', 'text': text_C},
                            {'id': 'D', 'text': text_D},
                        ]

                    seen_texts = set()
                    for o in options_data:
                        t_val = o['text'].strip()
                        if not t_val or t_val.lower() in seen_texts:
                            o['text'] = f"Option {o['id']}: {t_val}" if t_val else f"Option {o['id']}"
                        seen_texts.add(o['text'].strip().lower())

                subj = curr_set_obj.subject if curr_set_obj else subjects_map[curr_sec]

                # Boundary check for QuestionSet
                if curr_sec == 'VARC':
                    if is_va_question(q_text) or set_q_counter >= 4:
                        curr_set_obj = None

                elif curr_sec == 'DILR':
                    if curr_set_end_qn and qn > curr_set_end_qn:
                        curr_set_obj = None

                is_rc = (curr_sec == 'VARC' and curr_set_obj is not None)
                is_dilr = (curr_sec == 'DILR')
                topic = get_or_classify_topic(subj, q_text, is_rc=is_rc, is_dilr=is_dilr)

                if curr_set_obj:
                    set_q_counter += 1
                    q_set = curr_set_obj
                    q_set_order = set_q_counter
                else:
                    q_set = None
                    q_set_order = 1

                q_type = QuestionType.TITA if is_tita else QuestionType.MCQ
                marks = Decimal("3.00")
                neg = Decimal("0.00") if is_tita else Decimal("1.00")
                source_str = f"CAT {year} Slot {slot} - {curr_sec} Q{qn}"

                Question.objects.update_or_create(
                    subject=subj,
                    year=year,
                    slot=slot,
                    source=source_str,
                    defaults={
                        'topic': topic,
                        'question_set': q_set,
                        'set_order': q_set_order,
                        'question_text': q_text or f"Question {qn}",
                        'question_type': q_type,
                        'options': options_data,
                        'correct_answer': corr,
                        'marks': marks,
                        'negative_marking': neg,
                        'difficulty': DifficultyLevel.MEDIUM,
                        'is_active': True,
                        'verification_status': VerificationStatus.VERIFIED
                    }
                )
                imported += 1

            i += 1

    return extracted, verified, imported, skipped, flagged


def import_2023(pdf_path, year, slot, cat_exam, subjects_map):
    doc = fitz.open(pdf_path)
    slot_img_dir = os.path.join(IMAGE_BASE_DIR, str(year))
    os.makedirs(slot_img_dir, exist_ok=True)

    extracted = 0
    verified = 0
    imported = 0
    skipped = 0
    flagged = 0

    curr_sec = 'VARC'
    curr_set_obj = None
    last_comp_hash = None
    set_q_counter = 0
    rc_count = 0
    dilr_count = 0

    for pno in range(len(doc)):
        page = doc[pno]
        text = page.get_text()

        # Check for Comprehension
        lines = text.splitlines()
        for idx, l in enumerate(lines):
            if 'Section :\xa0VARC' in l or 'Section : VARC' in l:
                curr_sec = 'VARC'
            elif 'Section :\xa0DILR' in l or 'Section : DILR' in l:
                curr_sec = 'DILR'
            elif 'Section :\xa0QA' in l or 'Section : QA' in l:
                curr_sec = 'QA'

        if 'Comprehension:' in text:
            comp_start = text.index('Comprehension:') + len('Comprehension:')
            comp_end = len(text)
            for stop_word in ['SubQuestion No :', 'Question Type :']:
                if stop_word in text[comp_start:]:
                    comp_end = min(comp_end, comp_start + text[comp_start:].index(stop_word))
            raw_passage = text[comp_start:comp_end].strip()
            
            # Clean instruction prompt if present
            passage_lines = [l for l in raw_passage.splitlines() if not l.strip().startswith('The passage below is accompanied by')]
            passage_text = '\n'.join(passage_lines).strip()
            comp_hash = passage_text[:100]

            if comp_hash != last_comp_hash:
                last_comp_hash = comp_hash
                set_q_counter = 0

                img_md = ""
                for img in page.get_images():
                    xref = img[0]
                    pix = fitz.Pixmap(doc, xref)
                    if pix.width > 60 and pix.height > 60 and xref != 55:
                        img_filename = f"s{slot}_p{pno+1}_xref{xref}.png"
                        img_path = os.path.join(slot_img_dir, img_filename)
                        if not os.path.exists(img_path):
                            pix.save(img_path)
                        img_md += f"\n\n![Diagram](/pyq/cat/{year}/{img_filename})\n\n"

                full_set_content = (passage_text + img_md).strip()
                if curr_sec == 'VARC':
                    rc_count += 1
                    set_title = f"CAT {year} Slot {slot} - Reading Comprehension {rc_count}"
                    set_type = 'RC'
                else:
                    dilr_count += 1
                    set_title = f"CAT {year} Slot {slot} - DILR Set {dilr_count}"
                    set_type = 'DILR'

                subj = curr_set_obj.subject if curr_set_obj else subjects_map[curr_sec]
                curr_set_obj, _ = QuestionSet.objects.get_or_create(
                    subject=subj,
                    year=year,
                    slot=slot,
                    title=set_title,
                    defaults={
                        'content': full_set_content,
                        'set_type': set_type,
                        'source': f"CAT {year} Slot {slot}",
                        'verification_status': VerificationStatus.VERIFIED
                    }
                )
        else:
            curr_set_obj = None
            last_comp_hash = None
            set_q_counter = 0

        # Check for Question ID
        lines = text.splitlines()
        for idx, l in enumerate(lines):
            if 'Section :\xa0VARC' in l or 'Section : VARC' in l:
                curr_sec = 'VARC'
            elif 'Section :\xa0DILR' in l or 'Section : DILR' in l:
                curr_sec = 'DILR'
            elif 'Section :\xa0QA' in l or 'Section : QA' in l:
                curr_sec = 'QA'

            if 'Question ID :' in l:
                extracted += 1
                qid = l.split(':')[1].strip()

                qtype = 'MCQ'
                for l2 in lines[max(0, idx-5):min(len(lines), idx+5)]:
                    if 'Question Type :' in l2:
                        qtype = l2.split(':')[1].strip()

                ans = None
                if qtype == 'SA':
                    for l2 in lines:
                        if 'Possible Answer:' in l2:
                            ans = l2.split(':')[1].strip()
                else:
                    tick_rects = []
                    for img in page.get_images():
                        xref = img[0]
                        pix = fitz.Pixmap(doc, xref)
                        if pix.width == 16 and pix.height == 16:
                            tick_rects.extend(page.get_image_rects(xref))

                    opt_y = {}
                    blocks = page.get_text('blocks')
                    for b in blocks:
                        for line in b[4].splitlines():
                            for opt_num in [1, 2, 3, 4]:
                                if line.strip().startswith(f'{opt_num}.') and opt_num not in opt_y:
                                    opt_y[opt_num] = b[1]

                    if tick_rects and len(opt_y) == 4:
                        tick_y = tick_rects[0].y0
                        best_opt = min(opt_y.keys(), key=lambda o: abs(opt_y[o] - tick_y))
                        ans = {1: 'A', 2: 'B', 3: 'C', 4: 'D'}[best_opt]

                if not ans:
                    flagged += 1
                    continue
                verified += 1

                stmt_lines = []
                in_stmt = False
                for l3 in lines:
                    if l3.strip().startswith('Q.') or l3.strip().startswith('SubQuestion No :'):
                        in_stmt = True
                        if l3.strip().startswith('Q.'):
                            stmt_lines.append(re.sub(r'^Q\.\d+\s*', '', l3.strip()))
                    elif in_stmt and (l3.strip() == 'Ans' or 'Question Type' in l3):
                        break
                    elif in_stmt:
                        stmt_lines.append(l3.strip())

                q_statement = ' '.join(stmt_lines).strip()

                options_data = []
                if qtype == 'MCQ':
                    opts_text = {1: [], 2: [], 3: [], 4: []}
                    curr_opt_num = None
                    for l3 in lines:
                        for opt_n in [1, 2, 3, 4]:
                            if l3.strip().startswith(f'{opt_n}.'):
                                curr_opt_num = opt_n
                                rem = l3.strip()[2:].strip()
                                if rem:
                                    opts_text[opt_n].append(rem)
                                break
                        else:
                            if curr_opt_num is not None:
                                if 'Question Type' in l3 or 'Option 1 ID' in l3:
                                    break
                                if l3.strip():
                                    opts_text[curr_opt_num].append(l3.strip())

                    t_a = ' '.join(opts_text[1]).strip()
                    t_b = ' '.join(opts_text[2]).strip()
                    t_c = ' '.join(opts_text[3]).strip()
                    t_d = ' '.join(opts_text[4]).strip()

                    if not (t_a and t_b and t_c and t_d):
                        opt_imgs = [img for img in page.get_images() if img[0] not in [104, 105, 55, 108, 527]]
                        if len(opt_imgs) >= 4:
                            for idx_o, opt_letter in enumerate(['A', 'B', 'C', 'D']):
                                img_xref = opt_imgs[idx_o][0]
                                pix = fitz.Pixmap(doc, img_xref)
                                fn = f"s{slot}_p{pno+1}_opt_{opt_letter}.png"
                                pix.save(os.path.join(slot_img_dir, fn))
                                options_data.append({'id': opt_letter, 'text': f"![Option {opt_letter}](/pyq/cat/{year}/{fn})"})
                        else:
                            options_data = [
                                {'id': 'A', 'text': t_a or 'Option A'},
                                {'id': 'B', 'text': t_b or 'Option B'},
                                {'id': 'C', 'text': t_c or 'Option C'},
                                {'id': 'D', 'text': t_d or 'Option D'},
                            ]
                    else:
                        options_data = [
                            {'id': 'A', 'text': t_a},
                            {'id': 'B', 'text': t_b},
                            {'id': 'C', 'text': t_c},
                            {'id': 'D', 'text': t_d},
                        ]

                    seen_texts = set()
                    for o in options_data:
                        t_val = o['text'].strip()
                        if not t_val or t_val.lower() in seen_texts:
                            o['text'] = f"Option {o['id']}: {t_val}" if t_val else f"Option {o['id']}"
                        seen_texts.add(o['text'].strip().lower())

                subj = curr_set_obj.subject if curr_set_obj else subjects_map[curr_sec]
                is_rc = (curr_sec == 'VARC' and curr_set_obj is not None)
                is_dilr = (curr_sec == 'DILR')
                topic = get_or_classify_topic(subj, q_statement, is_rc=is_rc, is_dilr=is_dilr)

                if curr_set_obj:
                    set_q_counter += 1
                    q_set = curr_set_obj
                    q_set_order = set_q_counter
                else:
                    q_set = None
                    q_set_order = 1

                is_tita = (qtype == 'SA')
                question_type = QuestionType.TITA if is_tita else QuestionType.MCQ
                marks = Decimal("3.00")
                neg = Decimal("0.00") if is_tita else Decimal("1.00")
                source_str = f"CAT {year} Slot {slot} - QID {qid}"

                Question.objects.update_or_create(
                    subject=subj,
                    year=year,
                    slot=slot,
                    source=source_str,
                    defaults={
                        'topic': topic,
                        'question_set': q_set,
                        'set_order': q_set_order,
                        'question_text': q_statement or f"Question ID: {qid}",
                        'question_type': question_type,
                        'options': options_data,
                        'correct_answer': ans,
                        'marks': marks,
                        'negative_marking': neg,
                        'difficulty': DifficultyLevel.MEDIUM,
                        'is_active': True,
                        'verification_status': VerificationStatus.VERIFIED
                    }
                )
                imported += 1

    return extracted, verified, imported, skipped, flagged


def main():
    cat = Exam.objects.get(code='CAT')
    subjects = {
        'VARC': Subject.objects.get(exam=cat, code='VARC'),
        'DILR': Subject.objects.get(exam=cat, code='DILR'),
        'QA': Subject.objects.get(exam=cat, code='QA')
    }

    # Clean previous CAT questions and question sets to ensure 100% clean state
    Question.objects.filter(subject__exam=cat).delete()
    QuestionSet.objects.filter(subject__exam=cat).delete()

    year_stats = {}

    # Import 2023
    y_ext, y_ver, y_imp, y_skp, y_flg = 0, 0, 0, 0, 0
    for s in [1, 2, 3]:
        p = f'pyq_import/CAT/2023/CAT 2023 Question Paper with Answer Key for Slot {s}.pdf'
        e, v, i, sk, fl = import_2023(p, 2023, s, cat, subjects)
        y_ext += e; y_ver += v; y_imp += i; y_skp += sk; y_flg += fl
    year_stats[2023] = (y_ext, y_ver, y_imp, y_skp, y_flg)

    # Import 2024
    y_ext, y_ver, y_imp, y_skp, y_flg = 0, 0, 0, 0, 0
    for s in [1, 2, 3]:
        p = f'pyq_import/CAT/2024/CAT 2024 Question Paper with Answer Key for Slot {s}.pdf'
        e, v, i, sk, fl = import_2024_2025(p, 2024, s, cat, subjects)
        y_ext += e; y_ver += v; y_imp += i; y_skp += sk; y_flg += fl
    year_stats[2024] = (y_ext, y_ver, y_imp, y_skp, y_flg)

    # Import 2025
    y_ext, y_ver, y_imp, y_skp, y_flg = 0, 0, 0, 0, 0
    for s in [1, 2, 3]:
        p = f'pyq_import/CAT/2025/CAT 2025 Question Paper with Answer Key for Slot {s}.pdf'
        e, v, i, sk, fl = import_2024_2025(p, 2025, s, cat, subjects)
        y_ext += e; y_ver += v; y_imp += i; y_skp += sk; y_flg += fl
    year_stats[2025] = (y_ext, y_ver, y_imp, y_skp, y_flg)

    total_in_db = Question.objects.count()
    cat_in_db = Question.objects.filter(subject__exam=cat).count()
    gate_in_db = Question.objects.filter(subject__exam__code='GATE-CSE').count()
    sets_in_db = QuestionSet.objects.count()

    print("\n================ FINAL IMPORT SUMMARY ================")
    for y in [2023, 2024, 2025]:
        e, v, i, sk, fl = year_stats[y]
        print(f"CAT {y}: Extracted={e}, Verified={v}, Imported={i}, Skipped={sk}, Flagged={fl}")
    print(f"Total CAT Questions in DB: {cat_in_db}")
    print(f"Total GATE Questions in DB: {gate_in_db} (Preserved)")
    print(f"Total QuestionSets in DB: {sets_in_db}")
    print(f"Total Question Bank Size: {total_in_db}")

if __name__ == '__main__':
    main()
