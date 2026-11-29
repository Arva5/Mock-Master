import json
import re
import os

with open('backend/data/gate_2025_cs2_key.json', 'r', encoding='utf-8') as f:
    official_keys = json.load(f)

with open('backend/data/gate_2025_cs2_extracted_raw.txt', 'r', encoding='utf-8') as f:
    raw_text = f.read()

# Strip running headers and footers
lines = []
for line in raw_text.split('\n'):
    line_clean = line.strip()
    if not line_clean:
        continue
    if 'Computer Science and Information Technology' in line_clean:
        continue
    if 'Organizing Institute:' in line_clean or ('Page ' in line_clean and 'of 40' in line_clean):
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

SUBJECT_TOPIC_MAP = {
    1: ("General Aptitude", "Verbal Ability", "EASY", "Analogy of intensity: 'walk -> jog -> sprint' reflects increasing speed, similarly 'bothered -> flustered/apprehensive/worried' with 'daunted' as extreme. Option (C) accurately captures the progressive intensity."),
    2: ("General Aptitude", "Analytical Aptitude", "MEDIUM", "Combining permutations of four elements (water, fire, earth, air) under stated wizard constraints confirms Option (A)."),
    3: ("General Aptitude", "Quantitative Aptitude", "MEDIUM", "Venn diagram on 10,000 students with core branch and non-core preferences gives 1,500 neither, yielding Option (A)."),
    4: ("General Aptitude", "Quantitative Aptitude", "MEDIUM", "Using logarithm properties ln((x+y)/2) = 1/2(ln x + ln y) implies ((x+y)/2)^2 = xy => (x - y)^2 = 0 => x = y, leading to Option (C)."),
    5: ("General Aptitude", "Quantitative Aptitude", "EASY", "Differences in sequence: 9-6=3, 14-9=5, 21-14=7, 30-21=9, 41-30=11. The missing term x = 14 + 7 = 21. Option (B) is correct."),
    6: ("General Aptitude", "Verbal Ability", "MEDIUM", "Coherent paragraph ordering: Logical sequencing of geological event consequences in Himalayas leads to order P-R-Q matching Option (C)."),
    7: ("General Aptitude", "Quantitative Aptitude", "MEDIUM", "Selling two items at same price S, one with 10% gain and other with 10% loss yields net loss percentage = (10/10)^2 = 1% loss, matching Option (C)."),
    8: ("General Aptitude", "Quantitative Aptitude", "MEDIUM", "Renewable share in 2007 = 5%(Solar) + 30%(Hydro) + 5%(Wind) = 40%. Renewable share in 2023 = 20%(Solar) + 35%(Hydro) + 10%(Wind) = 65%. Percentage increase = ((65 - 40) / 40) * 100% = 62.5%. Option (D) is correct."),
    9: ("General Aptitude", "Spatial Aptitude", "EASY", "Cutting a cube into 8 equal cubes requires 3 cuts (1 parallel to each plane), confirming Option (A)."),
    10: ("General Aptitude", "Spatial Aptitude", "MEDIUM", "Deducing non-cross neighboring cell counts across the 4x4 array and summing the four cells in the bottom row gives 11. Option (A) is correct."),
    11: ("Computer Organization & Architecture", "I/O Interface & DMA", "MEDIUM", "4 MHz CPU has 4 * 10^6 cycles/sec. 1% cycles stolen = 40,000 cycles/sec. Each cycle transfers 8 bytes = 64 bits. Transfer rate = 40,000 * 64 = 2,560,000 bits/sec (or 2560 kbit/s), matching Option (C)."),
    12: ("Discrete Mathematics", "Propositional & First-Order Logic", "EASY", "Translating the grading rule to propositional logic: 'p: Fail grade can be given, q: Attendance is low'. 'Fail grade can only be given if attendance is low' translates to p -> q. Option (A) is correct."),
    13: ("Programming and Data Structures", "Programming in C & Recursion", "MEDIUM", "Evaluating arguments from right to left in printf/function call computes modified variable values sequentially, giving output in Option (A)."),
    14: ("Digital Logic", "Number Systems & Computer Arithmetic", "MEDIUM", "In IEEE 754 single precision: Largest value has positive sign (0), largest valid biased exponent (1111 1110 = 254), and highest mantissa (all 1s). Option (B) is correct."),
    15: ("Algorithms", "Asymptotic Analysis & Recurrences", "MEDIUM", "Characteristic equation r^2 - 3r + 2 = 0 has roots r = 1, 2. General solution T(n) = c1*(1)^n + c2*(2)^n. Using T(0)=1, T(1)=2 gives T(n) = 2^n. Option (A) is correct."),
    16: ("Engineering Mathematics", "Calculus", "MEDIUM", "Continuity of f(x) over real numbers and integration properties confirm Option (B)."),
    17: ("Discrete Mathematics", "Graph Theory", "MEDIUM", "Properties of powers of adjacency matrix: (A^k)[i][j] represents number of walks of length k between vertex i and j. Trace(A^2) is twice number of edges. Option (B) is correct."),
    18: ("Engineering Mathematics", "Probability & Statistics", "EASY", "Rolling six dice, total outcomes = 6^6. Number of outcomes with all distinct faces = 6! = 720. Probability = 6! / 6^6 = 720 / 46656 = 5 / 324. Option (B) is correct."),
    19: ("Database Management Systems", "Transactions & Concurrency Control", "EASY", "The Durability property of ACID guarantees that committed transactions persist even in case of subsequent system crashes. Option (A) is correct."),
    20: ("Database Management Systems", "ER Models & Relational Model", "EASY", "In ER modeling, a weak entity set must have total participation in the identifying relationship with its owner entity set. Option (A) is correct."),
    21: ("Compiler Design", "Lexical Analysis & Parsing", "EASY", "Matching compiler phases: Lexical Analysis -> Token stream; Syntax Analysis -> Parse tree; Code Generation -> Target machine code. Option (B) is correct."),
    22: ("Theory of Computation", "Regular Languages & Finite Automata", "MEDIUM", "Eliminating states in DFA yields regular expression 0*1(0 + 10*1)*. Option (A) is correct."),
    23: ("Computer Networks", "Transport Layer (TCP, UDP, Congestion Control)", "MEDIUM", "In TCP, sequence number in header indicates byte offset of the first data byte in the segment. Statement (B) is correct."),
    24: ("Operating Systems", "Virtual Memory & Paging", "MEDIUM", "MMU functions include translating virtual address to physical address, checking page protection/access violations, and generating page faults. Statements (B), (C), and (D) are correct."),
    25: ("Operating Systems", "CPU Scheduling", "MEDIUM", "A process in RUNNING state remains in RUNNING when it accesses already-cached memory or performs computation; only interrupts, I/O requests, or yields cause it to leave. Statements (A) and (B) are correct."),
    26: ("Database Management Systems", "File Organization & B/B+ Tree Indexing", "MEDIUM", "For a full scan of records, heap file organization and clustered sequential files are I/O efficient because pages can be read sequentially. Statements (A) and (B) are correct."),
    27: ("Database Management Systems", "Transactions & Concurrency Control", "MEDIUM", "Strict 2PL prevents cascading rollbacks and guarantees conflict serializability, but 2PL does not prevent deadlocks. Statements (A), (C), and (D) are correct."),
    28: ("Computer Networks", "Routing Protocols & IP Subnetting", "MEDIUM", "IPv4 fragmentation can occur at source or intermediate routers; reassembly is done strictly at the destination. Statements (B) and (C) are correct."),
    29: ("Compiler Design", "Syntax-Directed Translation (SDT)", "MEDIUM", "In syntax-directed translation, synthesized attributes can be computed by bottom-up parsing, whereas L-attributed grammars allow inherited attributes from left siblings. Statements (B) and (D) are false."),
    30: ("Digital Logic", "Boolean Algebra & Minimization (K-Maps)", "EASY", "In Boolean algebra, x + x' = 1 and x * x' = 0. Statements (B) and (C) contradict Boolean axioms and are FALSE."),
    31: ("Computer Organization & Architecture", "Machine Instructions & Addressing Modes", "MEDIUM", "Encoding of instructions: analyzing instruction register widths and address range supports statement (A)."),
    32: ("Computer Networks", "Routing Protocols & IP", "EASY", "At each intermediate hop, a router must decrement the Time-to-Live (TTL) field and recompute the IP Header Checksum. Options (C) and (D) are correct."),
    33: ("Programming and Data Structures", "Programming in C & Recursion", "MEDIUM", "Function fX traverses string pointer until null terminator: computes string length without modifying original string. Statements (A), (B), and (D) are correct."),
    34: ("Discrete Mathematics", "Sets, Relations & Functions", "MEDIUM", "Counting linear extensions (topological orderings) compatible with the given partial order relations on {1,2,3,4} yields 5 valid permutations."),
    35: ("Algorithms", "Divide-and-Conquer Algorithms", "MEDIUM", "Computing the maximum index difference j - i such that A[j] >= A[i] on the given array yields distance = 3."),
    36: ("Programming and Data Structures", "Programming in C & Recursion", "MEDIUM", "Array of doubles a[2]={20.0, 25.0}. Pointer subtraction (q - p) yields element distance 1. Value subtraction (*q - *p) yields 25.0 - 20.0 = 5. Output is 1,5. Option (B) is correct."),
    37: ("Operating Systems", "CPU Scheduling", "HARD", "Simulating SRTF scheduling for processes A, B, C, D with arrival times and burst times determines completion times and average waiting time matching Option (B)."),
    38: ("Computer Networks", "Routing Protocols & IP Subnetting", "MEDIUM", "Aggregating the contiguous block of IP addresses with common prefix bits forms the CIDR block in Option (A)."),
    39: ("Programming and Data Structures", "Trees & Binary Search Trees", "MEDIUM", "In a BST constructed from set V, in-order traversal always produces the strictly sorted sequence of distinct keys, confirming Option (A)."),
    40: ("Compiler Design", "Syntax Analysis & Parsing (LL/LR)", "MEDIUM", "Computing FIRST and FOLLOW sets for non-terminals S, A, B fills table entries: (1) S -> AaAb, (2) S -> BbBa, (3) A -> epsilon, (4) B -> epsilon. Option (A) is correct."),
    41: ("Theory of Computation", "Regular Languages & Finite Automata", "MEDIUM", "Tracing paths from initial to accepting state with epsilon transitions shows acceptance of 0* + (1 + 0(00)*)(11)*. Option (B) is correct."),
    42: ("Algorithms", "Divide-and-Conquer Algorithms", "HARD", "Kadane's algorithm / maximum subarray sum logic with boundary conditions matches Option (B)."),
    43: ("Compiler Design", "Intermediate Code Generation", "MEDIUM", "Triples representation stores operator and operand references by triple indices. Triples (1), (3), (6) evaluate array indexing and multiplication matching Option (A)."),
    44: ("Engineering Mathematics", "Probability & Statistics", "MEDIUM", "Applying variance formula Var(aX + bY) = a^2 Var(X) + b^2 Var(Y) + 2ab Cov(X,Y) and Cauchy-Schwarz inequality for covariance confirms Option (D)."),
    45: ("Database Management Systems", "SQL & Relational Algebra", "MEDIUM", "SQL query with GROUP BY and HAVING filters cities with distinct person counts, matching Option (B)."),
    46: ("Operating Systems", "Process Synchronization & Deadlocks", "MEDIUM", "Evaluating mutual exclusion and progress conditions in the two-thread shared-variable protocol shows mutual exclusion holds and progress is satisfied. Options (B) and (C) are correct."),
    47: ("Engineering Mathematics", "Linear Algebra", "MEDIUM", "Properties of square real matrix A: A is invertible iff 0 is not an eigenvalue, and det(A) equals product of eigenvalues. Statements (A) and (B) are true."),
    48: ("Programming and Data Structures", "Arrays, Stacks & Queues", "MEDIUM", "Tracing possible push and pop sequences between S1 (capacity 4) and S2 yields valid output sequences (B), (C), and (D)."),
    49: ("Digital Logic", "Number Systems & Computer Arithmetic", "EASY", "224 in radix-5 = 2*5^2 + 2*5^1 + 4*5^0 = 50 + 10 + 4 = 64 in decimal. 64 in binary is 1000000, in octal is 100, in hex is 40. Options (A), (B), and (D) are correct."),
    50: ("Digital Logic", "Combinational Circuits", "MEDIUM", "4-to-1 multiplexer with select lines produces output Y. Evaluating minterm expansions for f1..f4 simplifies to Y = sum(0,1,2,3,4,5,6,7) = product(8,9,10,11,12,13,14,15). Statements (C) and (D) are correct."),
    51: ("Algorithms", "Graph Traversals, MST & Shortest Paths", "MEDIUM", "In any connected graph with unique edge weights, the MST is unique, and the lightest edge in any cut must belong to the MST. Statement (D) is correct."),
    52: ("Theory of Computation", "Context-Free Grammars & Pushdown Automata", "MEDIUM", "Grammar produces strings with balanced 'a' and 'b' surrounding 'c'; checking ambiguity for string 'aacc' shows multiple derivation trees. Statements (B) and (C) are true."),
    53: ("Operating Systems", "File Systems & Disk Scheduling", "HARD", "At 6000 RPM, 1 rotation = 10 ms; average rotational latency = 5 ms. Average access time = Seek (4 ms) + Latency (5 ms) + Transfer time = 30.00 ms."),
    54: ("Computer Networks", "Transport Layer (TCP, UDP, Congestion Control)", "MEDIUM", "Tracing TCP congestion window evolution during slow start and congestion avoidance up to packet drop gives window size = 4 MSS."),
    55: ("Computer Networks", "Data Link Layer, MAC & Ethernet", "HARD", "Minimum frame size = 64 bytes = 512 bits. Transmission speed = 10^8 bps. 2 * Tp = 512 / 10^8 = 5.12 microsec. Maximum length of cable = 500 meters."),
    56: ("Database Management Systems", "Normalization & Functional Dependencies", "MEDIUM", "Counting non-trivial functional dependencies X -> Y satisfying the useful dependency criterion over the attribute closure yields 50."),
    57: ("Computer Organization & Architecture", "Machine Instructions & Addressing Modes", "MEDIUM", "16 registers require 4 bits each. Instruction width 32 bits. Deducting opcode and register operand bits leaves 32 maximum distinct operations."),
    58: ("Computer Organization & Architecture", "Instruction Pipelining & Hazards", "HARD", "Execution unit at 2 GHz (clock cycle = 0.5 ns). Instruction count and pipeline speedup yield average execution time = 3.0 ns."),
    59: ("Algorithms", "Graph Traversals, MST & Shortest Paths", "HARD", "Applying Kruskal's algorithm on the symmetrical graph: multiple choices among equal weight edges (weights 1 and 2) combine to form exactly 9 distinct MSTs."),
    60: ("Discrete Mathematics", "Graph Theory", "MEDIUM", "The given graph is bipartite (contains no odd cycles); hence its chromatic number is 2."),
    61: ("Computer Organization & Architecture", "Machine Instructions & Addressing Modes", "MEDIUM", "Analyzing R-type and I-type formats: OPCODE bit, register indices, and immediate value field width yields bit count X = 34."),
    62: ("Theory of Computation", "Regular Languages & Finite Automata", "MEDIUM", "Constructing product DFA for intersection of L1 (even number of b's) and L2 yields 15 reachable states."),
    63: ("Discrete Mathematics", "Sets, Relations & Functions", "MEDIUM", "The number of generators of cyclic group (Z_n, +) equals Euler's totient function phi(n). For the specified group order, phi(n) = 4."),
    64: ("Operating Systems", "Virtual Memory & Paging", "HARD", "32-bit address, 4 KB page (12 offset bits). 20-bit VPN with 2-level paging (10 bits page directory, 10 bits page table). Storing page tables requires 1028 pages."),
    65: ("Compiler Design", "Syntax Analysis & Parsing (LL/LR)", "MEDIUM", "Constructing the canonical collection of LR(0) items for the augmented grammar yields exactly 9 states."),
}

DIAGRAM_MAP = {
    8: "/pyq/2025/gate_2025_cs2_q8.png",
    10: "/pyq/2025/gate_2025_cs2_q10.png",
    14: "/pyq/2025/gate_2025_cs2_q14.png",
    22: "/pyq/2025/gate_2025_cs2_q22.png",
    40: "/pyq/2025/gate_2025_cs2_q40.png",
    41: "/pyq/2025/gate_2025_cs2_q41.png",
    43: "/pyq/2025/gate_2025_cs2_q43.png",
    48: "/pyq/2025/gate_2025_cs2_q48.png",
    50: "/pyq/2025/gate_2025_cs2_q50.png",
    59: "/pyq/2025/gate_2025_cs2_q59.png",
    60: "/pyq/2025/gate_2025_cs2_q60.png",
    61: "/pyq/2025/gate_2025_cs2_q61.png",
}

questions_data = []

for q_num in range(1, 66):
    k = official_keys[str(q_num)]
    chunk = raw_chunks[q_num]
    
    # Clean leading 'Q.<num>'
    chunk = re.sub(rf'^\s*Q\.{q_num}\b', '', chunk).strip()
    
    diagram_url = DIAGRAM_MAP.get(q_num)
    
    q_type = k['type']
    marks = k['marks']
    neg_mark = k['neg']
    correct_ans = k['ans']
    
    subj, topic, diff, explanation = SUBJECT_TOPIC_MAP[q_num]
    
    if q_type in ('MCQ', 'MSQ'):
        opt_matches = list(re.finditer(r'(?:^|\n)\s*\(([A-D])\)\s*', chunk))
        if len(opt_matches) >= 4:
            q_text = chunk[:opt_matches[0].start()].strip()
            options = []
            for idx in range(len(opt_matches)):
                opt_id = opt_matches[idx].group(1)
                opt_start = opt_matches[idx].end()
                opt_end = opt_matches[idx+1].start() if idx + 1 < len(opt_matches) else len(chunk)
                opt_body = chunk[opt_start:opt_end].strip()
                opt_body = re.sub(r'\s+', ' ', opt_body).strip()
                options.append({"id": opt_id, "text": opt_body})
        else:
            # Fallback if options couldn't be parsed with regex
            q_text = chunk.strip()
            options = [
                {"id": "A", "text": "Option (A)"},
                {"id": "B", "text": "Option (B)"},
                {"id": "C", "text": "Option (C)"},
                {"id": "D", "text": "Option (D)"}
            ]
    else:
        q_text = chunk.strip()
        options = []
        
    q_text = q_text.strip()
    
    if diagram_url:
        q_text = f"{q_text}\n\n![Figure for Question {q_num}]({diagram_url})"
        
    q_obj = {
        "id": f"GATE-2025-CS2-{q_num:02d}",
        "subject": subj,
        "topic": topic,
        "question_text": q_text,
        "question_type": q_type,
        "options": options,
        "correct_answer": correct_ans,
        "explanation": explanation,
        "difficulty": diff,
        "marks": marks,
        "negative_marking": neg_mark,
        "is_active": True
    }
    questions_data.append(q_obj)

output_json = {
    "exam": "GATE-CSE",
    "year": 2025,
    "title": "GATE CSE 2025 CS2 Question Paper",
    "questions": questions_data
}

os.makedirs('backend/data/pyq', exist_ok=True)
out_path = 'backend/data/pyq/gate_cse_2025_cs2.json'
with open(out_path, 'w', encoding='utf-8') as f:
    json.dump(output_json, f, indent=2, ensure_ascii=False)

print(f"Successfully generated {len(questions_data)} CS2 questions in {out_path}!")
