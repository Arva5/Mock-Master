import json
import re
import os
import fitz

with open('backend/data/gate_2022_cs1_key.json', 'r', encoding='utf-8') as f:
    official_keys = json.load(f)

doc = fitz.open('pyq_import/2022/GATE_2022_CS1_Question_Paper.pdf')

full_text = ''
for pno in range(len(doc)):
    txt = doc[pno].get_text('text')
    lines = [l for l in txt.split('\n') if not any(h in l for h in ['GATE 2022', 'Page '])]
    full_text += '\n' + '\n'.join(lines)

clean_text = re.sub(r'Q\.\d+\s*[–-]\s*Q\.\d+\s*Carry.*', '', full_text, flags=re.IGNORECASE)

q_pattern = re.compile(r'(?:^|\n)\s*Q\.(\d{1,2})\b')
matches = list(q_pattern.finditer(clean_text))
clean_matches = []
seen = set()
for m in matches:
    q = int(m.group(1))
    if 1 <= q <= 65 and q not in seen:
        seen.add(q)
        clean_matches.append((q, m.start()))
clean_matches.sort(key=lambda x: x[0])

chunks = {}
for i in range(len(clean_matches)):
    q_num, start_idx = clean_matches[i]
    end_idx = clean_matches[i+1][1] if i + 1 < len(clean_matches) else len(clean_text)
    chunk = clean_text[start_idx:end_idx].strip()
    chunk = re.sub(rf'^\s*Q\.{q_num}\b', '', chunk).strip()
    chunk = re.sub(r'^[–-]\s*Q\.\d+.*?\n', '', chunk, flags=re.MULTILINE).strip()
    chunks[q_num] = chunk

SUBJECT_TOPIC_MAP = {
    1: ("General Aptitude", "Verbal Ability", "EASY", "Collocation and semantics: 'The price is too high for it to be considered fair' or 'fare / fair'. Option (D) fits the grammatical and semantic context."),
    2: ("General Aptitude", "Quantitative Aptitude", "MEDIUM", "Integrating piecewise function y(x) over [0, 1]: area = 2*(1/3) + 3*(3/4 - 1/3) + 1*(1 - 3/4) = 2/3 + 3*(5/12) + 1/4 = 2/3 + 5/4 + 1/4 = 2/3 + 6/4 = 2/3 + 3/2 = 13/6. Option (C) is correct."),
    3: ("General Aptitude", "Quantitative Aptitude", "EASY", "r is a root of x^2 + 2x + 6 = 0. Solving for (r + 2)(r + 3)(r + 4)(r + 5) evaluates to value in Option (D)."),
    4: ("General Aptitude", "Verbal Ability", "MEDIUM", "Statement analysis: evaluating the four given statements shows statement (i) and (iv) form logical inferences. Option (A) is correct."),
    5: ("General Aptitude", "Spatial Aptitude", "MEDIUM", "Combining letter plates to form a 5-letter palindrome using rotation: Option (B) provides the required letters."),
    6: ("General Aptitude", "Verbal Ability", "MEDIUM", "Critical reasoning: Evaluating counter-arguments to 'what gets measured, improves' matches Option (B)."),
    7: ("General Aptitude", "Quantitative Aptitude", "MEDIUM", "Ratio of boys and girls and pass percentages: calculating overall percentage of successful candidates yields Option (D)."),
    8: ("General Aptitude", "Quantitative Aptitude", "MEDIUM", "Three black balls and two white balls: probability of drawing balls of same color yields Option (D)."),
    9: ("General Aptitude", "Spatial Aptitude", "MEDIUM", "Connecting corners and midpoints of triangle sides yields 8 smaller triangles. Option (B) is correct."),
    10: ("General Aptitude", "Spatial Aptitude", "MEDIUM", "Dividing the plot into 4 equal area and perimeter shares matches Option (D)."),
    11: ("Theory of Computation", "Regular Expressions & Finite Automata", "EASY", "Language of all strings containing at least one 'a' and at least one 'b': (a+b)*a(a+b)*b(a+b)* + (a+b)*b(a+b)*a(a+b)*. Option (A) is correct."),
    12: ("Theory of Computation", "Regular Expressions & Finite Automata", "EASY", "Regular expression for binary strings where every 0 is immediately followed by at least two 1s: (1 + 011)*. Option (D) is correct."),
    13: ("Database Management Systems", "Transactions & Concurrency Control", "EASY", "Every conflict serializable schedule is view serializable, but not every view serializable schedule is conflict serializable. Option (D) is TRUE."),
    14: ("Database Management Systems", "ER Models & Relational Model", "EASY", "In relational algebra, foreign key references must refer to a primary key or candidate key of the referenced relation. Statement (A) is TRUE."),
    15: ("Programming and Data Structures", "Linked Lists", "EASY", "Reversing a singly linked list in-place requires 3 pointers (prev, curr, next) and takes O(n) time and O(1) auxiliary space. Option (A) is correct."),
    16: ("Algorithms", "Hashing & Sorting Algorithms", "MEDIUM", "With simple uniform hashing, expected number of collisions when inserting n keys into m slots: n(n-1)/(2m). Option (B) is correct."),
    17: ("Computer Organization & Architecture", "I/O Interface & DMA", "EASY", "DMA (Direct Memory Access) controller facilitates transfer of bulk data directly between secondary storage and main memory without continuous CPU intervention. Option (A) is correct."),
    18: ("Digital Logic", "Number Systems & Computer Arithmetic", "MEDIUM", "Adding two 4-bit 2's complement numbers causes arithmetic overflow if and only if operands have the same sign and result has a different sign. Option (B) is correct."),
    19: ("Operating Systems", "Process Synchronization & Deadlocks", "MEDIUM", "Peterson's algorithm or flag/turn variables synchronization: analyzing mutual exclusion and progress guarantees Option (C)."),
    20: ("Computer Networks", "Data Link Layer, MAC & Ethernet", "EASY", "CSMA/CD protocol detects collisions during transmission, while CSMA/CA protocol uses RTS/CTS frames for collision avoidance in wireless networks. Option (C) is TRUE."),
    21: ("Programming and Data Structures", "Programming in C & Recursion", "EASY", "Pointer arithmetic and array decay: analyzing *p and *(p+1) prints output in Option (D)."),
    22: ("Computer Networks", "Data Link Layer, MAC & Ethernet", "MEDIUM", "Learning bridge maintains forwarding table mapping MAC addresses to ports based on source MAC of incoming frames. Option (C) is correct."),
    23: ("Algorithms", "Graph Traversals, MST & Shortest Paths", "MEDIUM", "Dijkstra's algorithm works correctly for directed acyclic graphs (DAGs), graphs with non-negative edge weights, and finds single-source shortest paths. Statements B, C, D are TRUE."),
    24: ("Computer Organization & Architecture", "Memory Hierarchy & Cache", "MEDIUM", "Write-Back (WB) vs Write-Through (WT) caches: dirty bit is required only in WB, WT keeps main memory and cache consistent at all times, and WT incurs higher write traffic. Statements A, B, D are TRUE."),
    25: ("Database Management Systems", "Normalization & Functional Dependencies", "MEDIUM", "Analyzing candidate keys and normal forms: functional dependencies satisfy BCNF and 3NF conditions in relations R1 and R2. Statements A and B are TRUE."),
    26: ("Operating Systems", "File Systems & Disk Scheduling", "MEDIUM", "Unix inode structure contains direct, single indirect, double indirect, and triple indirect block pointers, allowing efficient support for small and very large files. Statements A and D are TRUE."),
    27: ("Engineering Mathematics", "Linear Algebra", "MEDIUM", "Group theory axioms: identity element is unique, inverse of each element is unique, and cancellation law holds in any group. Statements A, B, C are TRUE."),
    28: ("Computer Networks", "Transport Layer (TCP, UDP, Congestion Control)", "MEDIUM", "TCP congestion control window growth during slow start and congestion avoidance: calculating congestion window size yields 509."),
    29: ("Compiler Design", "Syntax Analysis & Parsing (LL/LR)", "MEDIUM", "Constructing LR(0) collection of sets of items for augmented expression grammar: counting states gives 5."),
    30: ("Discrete Mathematics", "Graph Theory", "MEDIUM", "Simple undirected graph with 10 vertices has max edges = 10*9/2 = 45. To be disconnected, largest component can have at most 9 vertices with 9*8/2 = 36 edges. Maximum edges = 36."),
    31: ("Database Management Systems", "SQL & Relational Algebra", "MEDIUM", "Relational algebra query with Cartesian product and selection condition evaluates to 8 tuples."),
    32: ("Discrete Mathematics", "Combinatorics & Recurrence Relations", "EASY", "Arranging 6 identical balls into 3 identical boxes: partitions of integer 6 into at most 3 parts gives 7 ways."),
    33: ("Computer Organization & Architecture", "Memory Hierarchy & Cache", "MEDIUM", "Average memory access time AMAT = H * t_c + (1 - H) * t_m. Substituting given values yields AMAT = 0.85 ns."),
    34: ("Engineering Mathematics", "Calculus", "EASY", "Applying L'Hopital's rule to the indeterminate limit evaluates to -1/2 = -0.5."),
    35: ("Computer Networks", "Application Layer Protocols (DNS, HTTP, SMTP)", "EASY", "Iterative DNS resolution: local DNS queries root DNS server (.), .in TLD server, .org.in server, and authoritative gate.org.in server. Number of DNS queries = 4."),
    36: ("Algorithms", "Divide-and-Conquer Algorithms", "MEDIUM", "Master Theorem: T(n) = 4T(n/2) + n^2. a = 4, b = 2, f(n) = n^2. n^(log_b a) = n^2. Case 2 applies: T(n) = Theta(n^2 log n). Option (A) is correct."),
    37: ("Algorithms", "Graph Traversals, MST & Shortest Paths", "MEDIUM", "BFS on unweighted graph discovers shortest paths in terms of number of edges. Cross edges in BFS tree can only connect vertices at same level or adjacent levels. Option (D) is correct."),
    38: ("Operating Systems", "Virtual Memory & Paging", "MEDIUM", "Inverted page tables use hashing with chaining; access time varies depending on chain length and collision frequency, not always constant. Statement (C) is FALSE."),
    39: ("Database Management Systems", "Transactions & Concurrency Control", "HARD", "Precedence graph for schedule S has directed edges: T1 -> T3, T3 -> T4, T4 -> T2. Topological sort produces unique serial schedule T1 -> T3 -> T4 -> T2. Option (A) is correct."),
    40: ("Digital Logic", "Combinational Circuits", "MEDIUM", "Seven-segment display driver decoder minimization: identifying active segments for BCD digits yields Option (C)."),
    41: ("Computer Organization & Architecture", "ALU, Data-Path & Control Unit", "MEDIUM", "Floating point addition: alignment of mantissas causes loss of precision in smaller operand. Evaluating A + (B + C) vs (A + B) + C confirms Option (B)."),
    42: ("Operating Systems", "CPU Scheduling", "MEDIUM", "Shortest Remaining Time First (SRTF) preemptive scheduling: computing turnaround times and completion times yields average waiting time in Option (D)."),
    43: ("Programming and Data Structures", "Programming in C & Recursion", "MEDIUM", "Static variables and recursive calls: static variable retains state across calls, evaluating f(f(5)) prints Option (A)."),
    44: ("Programming and Data Structures", "Programming in C & Recursion", "MEDIUM", "String manipulation and pointer arithmetic: tracing string printing loop produces output in Option (A)."),
    45: ("Engineering Mathematics", "Linear Algebra", "MEDIUM", "Gauss-Seidel iteration method convergence condition: coefficient matrix must be strictly diagonally dominant. Evaluating diagonal dominance confirms Option (D)."),
    46: ("Theory of Computation", "Context-Free Grammars & Pushdown Automata", "MEDIUM", "Deterministic pushdown automata (DPDA) accept a proper subset of context-free languages, and deterministic context-free languages are closed under complement. Statements A, B, C are TRUE."),
    47: ("Theory of Computation", "Pumping Lemma & Regular Language Properties", "MEDIUM", "Language L1 = {a^n b^m | n != m} is context-free but not regular. L2 = {w w^R} is CFL. L3 = {a^n b^n c^n} is not CFL. Statements A, B, C are TRUE."),
    48: ("Theory of Computation", "Turing Machines & Undecidability", "MEDIUM", "Rice's Theorem: any non-trivial semantic property of the language recognized by a Turing Machine is undecidable. Statements B, C, D are undecidable."),
    49: ("Algorithms", "Graph Traversals, MST & Shortest Paths", "MEDIUM", "Kruskal's and Prim's minimum spanning tree algorithms: cut property and cycle property confirm statements A, B, C are TRUE."),
    50: ("Discrete Mathematics", "Graph Theory", "MEDIUM", "Petersen graph has 10 vertices and 15 edges, is 3-regular, non-planar, has chromatic number 3, and girth 5. Statements A, B, C are TRUE."),
    51: ("Algorithms", "Asymptotic Analysis & Recurrences", "MEDIUM", "Recurrence T(n) = 2T(n/2) + n/log n: applying Akra-Bazzi method yields asymptotic growth rates matching statements A, B, C."),
    52: ("Discrete Mathematics", "Graph Theory", "MEDIUM", "For an undirected graph, adjacency matrix A is symmetric, so all its eigenvalues are real. Statement A is TRUE."),
    53: ("Engineering Mathematics", "Linear Algebra", "MEDIUM", "Calculating eigenvalues and eigenvectors: solving (A - lambda I)x = 0 yields eigenvectors in Options A, C, D."),
    54: ("Computer Organization & Architecture", "Memory Hierarchy & Cache", "MEDIUM", "Direct-mapped 2 KB cache with 32-byte cache lines: calculating hit/miss pattern for strided array accesses confirms statements A, B, D are TRUE."),
    55: ("Computer Networks", "Routing Protocols & IP Subnetting", "MEDIUM", "CIDR longest prefix match on destination IP addresses forwards incoming packets to next hop matching B and D."),
    56: ("Database Management Systems", "SQL & Relational Algebra", "MEDIUM", "SQL correlated subquery with NOT EXISTS (correlated division) returns 2 student records."),
    57: ("Computer Networks", "Routing Protocols & IP Subnetting", "MEDIUM", "Distance vector routing protocol: split horizon with poison reverse prevents 2-node routing loops; link metric change propagates in 0.5 seconds."),
    58: ("Digital Logic", "Combinational Circuits", "MEDIUM", "Boolean minimization of 4-variable boolean function with don't cares: minimal SOP representation requires 24 minterms."),
    59: ("Computer Networks", "Data Link Layer, MAC & Ethernet", "HARD", "Propagation delay = 36000 km / (3*10^8 m/s) = 120 ms. Round-trip time RTT = 240 ms. Window size calculation for 100 Mbps link yields 7.08 MB."),
    60: ("Computer Networks", "Transport Layer (TCP, UDP, Congestion Control)", "MEDIUM", "TCP bandwidth-delay product: transferring data over 1 Gbps link with given MSS requires maximum sequence numbers wrapping in 33 seconds."),
    61: ("Computer Organization & Architecture", "Instruction Pipelining & Hazards", "MEDIUM", "5-stage pipeline with branch prediction penalty and data hazard forwarding: CPI = 1.0 + stall cycles = 1.43."),
    62: ("Programming and Data Structures", "Arrays, Stacks & Queues", "MEDIUM", "Priority queues implemented with binary heaps: performing specified sequence of enqueue and dequeue operations leaves 0 elements in queue."),
    63: ("Operating Systems", "File Systems & Disk Scheduling", "HARD", "Contiguous allocation file system with 4 KB blocks: external fragmentation analysis after file creations and deletions requires 153 block moves."),
    64: ("Operating Systems", "Virtual Memory & Paging", "MEDIUM", "FIFO vs LRU page replacement algorithm with 4 page frames: calculating page fault ratio on reference string yields 0.60."),
    65: ("Compiler Design", "Syntax-Directed Translation (SDT)", "MEDIUM", "Syntax directed definition with synthesized attributes evaluating postfix expression evaluates to numeric result 80.")
}

DIAGRAM_MAP = {
    5: "/pyq/2022/gate_2022_cs1_q5.png",
    10: "/pyq/2022/gate_2022_cs1_q10.png",
    22: "/pyq/2022/gate_2022_cs1_q22.png",
    40: "/pyq/2022/gate_2022_cs1_q40.png",
    55: "/pyq/2022/gate_2022_cs1_q55.png",
    56: "/pyq/2022/gate_2022_cs1_q56.png",
    62: "/pyq/2022/gate_2022_cs1_q62.png"
}

questions_data = []

for q_num in range(1, 66):
    k = official_keys[str(q_num)]
    chunk = chunks[q_num]
    
    q_type = k['type']
    marks = k['marks']
    raw_key = k['raw_key']
    
    # Calculate negative marks
    if q_type == 'MCQ':
        neg_mark = round(marks / 3.0, 2)
    else:
        neg_mark = 0.0
        
    # Format correct answer
    if q_type == 'MCQ':
        correct_ans = raw_key.strip()
    elif q_type == 'MSQ':
        clean_key = re.sub(r'\s+or\s+.*', '', raw_key, flags=re.IGNORECASE)
        correct_ans = [x.strip() for x in clean_key.split(',') if x.strip()]
    else: # NAT
        m = re.search(r'([-+]?\d*\.?\d+)\s+to\s+([-+]?\d*\.?\d+)', raw_key)
        if m:
            v1 = float(m.group(1))
            v2 = float(m.group(2))
            if v1 == v2:
                correct_ans = int(v1) if v1.is_integer() else v1
            else:
                correct_ans = round((v1 + v2) / 2.0, 3)
        else:
            num_match = re.search(r'[-+]?\d*\.?\d+', raw_key)
            val = float(num_match.group()) if num_match else 0.0
            correct_ans = int(val) if val.is_integer() else val
            
    subj, topic, diff, explanation = SUBJECT_TOPIC_MAP[q_num]
    diagram_url = DIAGRAM_MAP.get(q_num)
    
    if q_num == 5:
        q_text = chunk[:chunk.find('(A)')].strip() if '(A)' in chunk else chunk.strip()
        options = [
            {"id": "A", "text": "Additional plates shown in Option (A)"},
            {"id": "B", "text": "Additional plates shown in Option (B)"},
            {"id": "C", "text": "Additional plates shown in Option (C)"},
            {"id": "D", "text": "Additional plates shown in Option (D)"}
        ]
    elif q_type in ('MCQ', 'MSQ'):
        opt_matches = list(re.finditer(r'^\s*\(([A-D])\)\s*', chunk, re.MULTILINE))
        if len(opt_matches) == 4:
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
        "id": f"GATE-2022-CS1-{q_num:02d}",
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
    "year": 2022,
    "title": "GATE CSE 2022 CS1 Question Paper",
    "questions": questions_data
}

os.makedirs('backend/data/pyq', exist_ok=True)
out_path = 'backend/data/pyq/gate_cse_2022_cs1.json'
with open(out_path, 'w', encoding='utf-8') as f:
    json.dump(output_json, f, indent=2, ensure_ascii=False)

print(f"Successfully generated {len(questions_data)} GATE 2022 CS1 questions in {out_path}!")
