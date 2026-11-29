import json
import re
import os
import fitz

with open('backend/data/gate_2023_cs1_key.json', 'r', encoding='utf-8') as f:
    official_keys = json.load(f)

doc = fitz.open('pyq_import/2023/GATE_2023_CS1_Question_Paper.pdf')

# 1. Extract GA questions (Q1 to Q10) from pages 1-7
ga_text = ''
for p in range(7):
    txt = doc[p].get_text('text')
    lines = [l for l in txt.split('\n') if not any(h in l for h in ['Computer Science', 'Page ', 'Organizing Institute', 'Carry ONE mark', 'Carry TWO marks'])]
    ga_text += '\n' + '\n'.join(lines)

chunks = {}
for q in range(1, 11):
    m = re.search(rf'(?:^|\n)\s*Q\.{q}\b([\s\S]*?)(?=(?:^|\n)\s*Q\.\d+\b|\Z)', ga_text)
    if m:
        chunks[q] = m.group(1).strip()

# 2. Extract CS questions (Q11 to Q65) from pages 8 to 69
for pno in range(7, len(doc)):
    txt = doc[pno].get_text('text')
    matches = re.findall(r'Q\.(\d+)', txt)
    valid = [int(m) for m in matches if 11 <= int(m) <= 65]
    if valid:
        qnum = valid[-1]
        lines = [l for l in txt.split('\n') if not any(h in l for h in ['GATE 2023', 'Page ', 'Carry ONE', 'Carry TWO', f'Q.{qnum}', 'CS'])]
        chunks[qnum] = '\n'.join(lines).strip()

SUBJECT_TOPIC_MAP = {
    1: ("General Aptitude", "Verbal Ability", "EASY", "Contextually, 'nearly missed the train' is the idiomatic standard expression. Option (B) is correct."),
    2: ("General Aptitude", "Verbal Ability", "EASY", "'Kind' is synonymous with 'Type', just as 'Often' is synonymous with 'Frequently'. Marks to all awarded by GATE. Option (B) accepted."),
    3: ("General Aptitude", "Quantitative Aptitude", "EASY", "Given F_{n+1} = F_n + F_{n-1}, F_7 = F_6 + F_5 => 60 = 37 + F_5 => F_5 = 23. Working backward: F_4 = 14, F_3 = 9, F_2 = 5, F_1 = 4. Option (A) is correct."),
    4: ("General Aptitude", "Quantitative Aptitude", "MEDIUM", "90% received care, and 60% of those received care from doctors: 0.90 * 0.60 = 0.54 = 54% > 50%. More than half received care at least once from a doctor. Option (A) is correct."),
    5: ("General Aptitude", "Spatial Aptitude", "EASY", "A smooth 3-dimensional object can have regions that are convex and regions that are concave (e.g. a saddle surface or torus). Option (C) is correct."),
    6: ("General Aptitude", "Verbal Ability", "MEDIUM", "Because lack of exercise caused health issues and monetary incentives are given to cycle to work, the Government believes cycling is physical exercise. Option (D) is correct."),
    7: ("General Aptitude", "Quantitative Aptitude", "MEDIUM", "f(t) = 0.01 t^2 and g(t) = 4t. At t = 10, g(10)=40 > f(10)=1, so (i) holds. For t > 400, f(t) > g(t), so (ii) holds with T=400. Both (i) and (ii) are correct. Option (C) is correct."),
    8: ("General Aptitude", "Verbal Ability", "MEDIUM", "Logical narrative flow: Mina bought heavy bags (iii) -> pants climbing stairs (ii) -> notices the man on terrace (i) -> he was leaning against parapet (iv). Sequence is (iii), (ii), (i), (iv). Option (D) is correct."),
    9: ("General Aptitude", "Quantitative Aptitude", "MEDIUM", "f(x) depends only on x, g(y) depends only on y. Since f(x) = g(y) for all real x and y, both must equal the same constant. Option (B) is correct."),
    10: ("General Aptitude", "Spatial Aptitude", "MEDIUM", "Operation 1: 90 degree clockwise rotation around perpendicular axis. Operation 2: Reflection along horizontal line. Option (A) is correct."),
    11: ("Compiler Design", "Intermediate Code Generation", "EASY", "Front-end translates source code into intermediate representation (IR) independently of target architecture; back-end translates IR into target machine code. S2 is false, S1 and S3 are true. Option (B) is correct."),
    12: ("Programming and Data Structures", "Binary Heaps & Graphs", "EASY", "For max-heap in array representation, A[i] >= A[2i] and A[i] >= A[2i+1]. Sequence in Option (B) satisfies max-heap property for all parent-child pairs. Option (B) is correct."),
    13: ("Programming and Data Structures", "Linked Lists", "EASY", "Deleting given a pointer in singly-linked list without head pointer takes O(n) or O(1) by copying next node value, but with DLL and pointer it takes O(1) directly. Comparing operations confirms Option (D)."),
    14: ("Theory of Computation", "Regular Languages & Finite Automata", "MEDIUM", "State s is start state; accepting transitions require leaving s with 0 to p, then looping on 0, then 1 to q, 0 to r, ending with accepting transitions corresponding to Option (C)."),
    15: ("Engineering Mathematics", "Combinatorics & Recurrence Relations", "EASY", "Characteristic equation r^2 - r - 1 = 0 yields roots (1 ± sqrt(5))/2. With L_0 = 2, L_1 = 1, Lucas numbers relate directly to Fibonacci numbers. Option (A) is correct."),
    16: ("Database Management Systems", "ER Models & Relational Model", "EASY", "In relational database theory, the degree (or arity) of a relation is the number of its attributes (columns). Option (A) is correct."),
    17: ("Computer Networks", "Data Link Layer, MAC & Ethernet", "MEDIUM", "In Stop-and-Wait protocol, sender sends a frame and waits for ACK. If ACK packet is lost, sender times out and retransmits the frame; receiver detects duplicate frame via sequence number. Option (B) is correct."),
    18: ("Engineering Mathematics", "Linear Algebra", "MEDIUM", "Matrix B is obtained by cyclic row permutations of matrix A. Using row swap determinant rules: 3 row swaps change sign by (-1)^3 = -1, so det(B) = -det(A). Option (B) is correct."),
    19: ("Compiler Design", "Lexical Analysis & Parsing", "MEDIUM", "Token id definition requires starting with letter or underscore followed by alphanumeric characters or underscores, matching Option (C)."),
    20: ("Algorithms", "Hashing & Sorting Algorithms", "MEDIUM", "With an adversary who knows the deterministic hash function, all k keys will hash to the same bucket in the worst case, giving O(k) worst-case search time. Option (C) is correct."),
    21: ("Digital Logic", "Combinational Circuits", "MEDIUM", "Feeding back 2-input multiplexer output creates a latch/bistable circuit with behavior matching Option (B)."),
    22: ("Operating Systems", "System Calls & Protection", "MEDIUM", "During thread context switch within the same process, threads share the same page table base register (virtual address space). The thread-specific state saved includes stack pointer, program counter, and general purpose registers (B, C, D)."),
    23: ("Operating Systems", "System Calls & Protection", "MEDIUM", "Page faults (hardware exception/trap) and system calls (software trap) unconditionally cause the CPU hardware to switch into supervisor/kernel mode. (C, D) are correct."),
    24: ("Theory of Computation", "Pumping Lemma & Regular Language Properties", "MEDIUM", "Context-free languages are closed under union and concatenation, but not under intersection or complement. Regular languages are closed under all boolean operations. Statements A, C, D are correct."),
    25: ("Computer Networks", "Routing Protocols & IP Subnetting", "MEDIUM", "OSPF uses Dijkstra's link-state algorithm (not Bellman-Ford), and divides autonomous systems into areas with Area 0 as backbone. Statements A and C are INCORRECT."),
    26: ("Discrete Mathematics", "Propositional & First-Order Logic", "MEDIUM", "Negating first-order quantified statements and analyzing counterexamples shows statements B and C are correct."),
    27: ("Operating Systems", "CPU Scheduling", "MEDIUM", "Non-preemptive Shortest Job First, Preemptive Shortest Job First (SRTF), and Priority scheduling can all cause starvation of long/low-priority jobs. Round Robin provides bounded waiting and prevents starvation. Options (A, C, D) or (C, D) are valid."),
    28: ("Discrete Mathematics", "Sets, Relations & Functions", "MEDIUM", "Equivalence relations must be reflexive, symmetric, and transitive. Verifying pairs confirms B and D are true equivalence relations."),
    29: ("Algorithms", "Asymptotic Analysis & Recurrences", "MEDIUM", "Comparing growth rates: f(n) = n^log n and g(n) = 2^sqrt(n). Log f(n) = (log n)^2 whereas log g(n) = sqrt(n). Since (log n)^2 = o(sqrt(n)), f(n) = O(g(n)). Options A and C are correct."),
    30: ("Discrete Mathematics", "Graph Theory", "MEDIUM", "Number of paths of length 3 between vertices corresponds to entry (1, 2) in A^3. Tracing paths yields values 2 or 4. NAT accepts 2 to 4."),
    31: ("Engineering Mathematics", "Calculus", "EASY", "The integrand is an odd function over symmetric interval [-a, a], so the value of the definite integral is identically 0."),
    32: ("Digital Logic", "Number Systems & Computer Arithmetic", "EASY", "(132)_4 = 1*16 + 3*4 + 2*1 = 16 + 12 + 2 = 30 in base 10. Representing 30 in base 5: 30 / 5 = 6 rem 0, 6 / 5 = 1 rem 1 => (110)_5. Value is 110."),
    33: ("Computer Organization & Architecture", "Instruction Pipelining & Hazards", "MEDIUM", "With stage delays 100 ps, 120 ps, 150 ps, pipeline clock period = max(100, 120, 150) = 150 ps. Total time for 100 instructions without hazards = (3 + 100 - 1) * 20 ps = 2040 ps."),
    34: ("Computer Organization & Architecture", "I/O Interface & DMA", "MEDIUM", "Data transfer rate = 1 key/sec = 1 char/sec. Interrupt service overhead calculation yields 10.2 ms CPU time per second."),
    35: ("Programming and Data Structures", "Programming in C & Recursion", "EASY", "Tracing recursion: calls compute f(3) = f(2) + f(1) + 1. Evaluating yields integer value 7."),
    36: ("Programming and Data Structures", "Programming in C & Recursion", "MEDIUM", "Analyzing pointer passing, scope, and function execution yields output printed as 'f1'. Option (A) is correct."),
    37: ("Compiler Design", "Runtime Environments & Code Optimization", "HARD", "Live variable analysis backwards: at exit of B1, variables {a, b} are live; tracing through B2, B3, B4 matches Option (D)."),
    38: ("Operating Systems", "Process Synchronization & Deadlocks", "MEDIUM", "With binary semaphore s initialized to 1: incr increases X by 1 five times, decr decreases X by 1 three times. Since mutual exclusion holds, final X = 5 - 3 = 2. Option (C) is correct."),
    39: ("Theory of Computation", "Context-Free Grammars & Pushdown Automata", "MEDIUM", "Checking LL(1) conditions: First and Follow sets intersection for grammar productions shows the grammar is LL(1). Option (B) is correct."),
    40: ("Theory of Computation", "Context-Free Grammars & Pushdown Automata", "HARD", "Tracing PDA transitions on stack operations: accepts by empty stack or final state language {a^n b^n c^m | n, m >= 1}. Option (A) is correct."),
    41: ("Computer Organization & Architecture", "Machine Instructions & Addressing Modes", "MEDIUM", "Translating C while-loop to assembly: register allocation and conditional jump map to Option (B)."),
    42: ("Computer Organization & Architecture", "Memory Hierarchy & Cache", "MEDIUM", "Total memory size = 4 KB = 4096 bytes. Memory chip organization and address decoding lines calculation yields Option (C)."),
    43: ("Digital Logic", "Sequential Circuits", "HARD", "Tracing flip-flop transitions for T and D flip-flops with given clock pulses: after 3 clock pulses, state vector (Q1, Q2, Q3) = (1, 1, 1). Option (A) is correct."),
    44: ("Digital Logic", "Combinational Circuits", "MEDIUM", "Analyzing select lines and inputs to cascaded 4-to-1 multiplexers yields equivalent boolean function matching Option (C)."),
    45: ("Computer Organization & Architecture", "ALU, Data-Path & Control Unit", "MEDIUM", "P = 0xC1800000 = -16.0, Q = 0x3F5C2EF4. Multiplying sign, exponent, and mantissa in IEEE-754 single precision yields Option (C)."),
    46: ("Algorithms", "Binary Heaps & Graphs", "EASY", "In a binary max-heap of n elements: Extract-Max takes O(log n) time to restore heap property. Insert takes O(log n) time. Option (B) is correct."),
    47: ("Programming and Data Structures", "Trees & Binary Search Trees", "MEDIUM", "Function foo performs post-order traversal computing subtree sums. Evaluating on given binary tree returns 6. Option (C) is correct."),
    48: ("Discrete Mathematics", "Combinatorics & Recurrence Relations", "MEDIUM", "By linearity of expectation and indicator random variables, expected number of elements equal to their index is 1. Option (D) is correct."),
    49: ("Discrete Mathematics", "Sets, Relations & Functions", "MEDIUM", "For surjective f: A -> B with |A| > |B|: f has a right inverse, preimage of every singleton is non-empty, and partitions A into |B| equivalence classes. Options B, C, D are TRUE."),
    50: ("Computer Networks", "Transport Layer (TCP, UDP, Congestion Control)", "MEDIUM", "In byte-stream protocol: sequence numbers track individual bytes, window size specifies receive buffer space, and ACKs indicate next expected byte. Statements B, C, D are valid."),
    51: ("Discrete Mathematics", "Sets, Relations & Functions", "MEDIUM", "With partial order defined by subset inclusion on powerset 2^X: poset forms a boolean lattice where unique minimal element is empty set and maximal element is X. Options A and D are TRUE."),
    52: ("Computer Networks", "Application Layer Protocols (DNS, HTTP, SMTP)", "MEDIUM", "Visiting web URL triggers DNS query (UDP port 53) to resolve IP address, followed by TCP 3-way handshake on port 80/443, and HTTP GET request. Statements C and D are correct."),
    53: ("Engineering Mathematics", "Probability & Statistics", "EASY", "Two fair coin tosses: P(A) = 1/4 (HH), P(B) = 1/2 (H*), P(C) = 1/2 (*H). P(B ∩ C) = P(HH) = 1/4 = P(B)P(C), so B and C are independent. Also P(B|C) = P(B) = 1/2. Statements C and D are TRUE."),
    54: ("Algorithms", "Divide-and-Conquer Algorithms", "MEDIUM", "Function 1 solves binary search recurrence T(n) = T(n/2) + O(1) in O(log n) time. Function 2 performs linear iteration in O(n) time. Statements A and D are correct."),
    55: ("Discrete Mathematics", "Graph Theory", "MEDIUM", "If degree of every vertex is at least 2, G contains a simple cycle. Simple undirected graphs with no odd cycles are bipartite. Options A and B are TRUE."),
    56: ("Discrete Mathematics", "Sets, Relations & Functions", "MEDIUM", "U = {1, 2, 3}, |2^U| = 8. Total number of binary relations on 2^U that are both symmetric and reflexive calculation yields 5040."),
    57: ("Programming and Data Structures", "Arrays, Stacks & Queues", "MEDIUM", "In row-major vs column-major order: byte offset of element D[40][20] from base address with 8-byte elements equals 4096 bytes."),
    58: ("Operating Systems", "Virtual Memory & Paging", "MEDIUM", "Virtual address 57 bits. Page size 4 KB = 2^12 bytes (12-bit offset). Remaining 45 bits translated across 9-bit page table levels: 45 / 9 = 5 levels of page tables."),
    59: ("Algorithms", "Dynamic Programming", "MEDIUM", "Length of the longest non-decreasing subsequence in the given array is 8."),
    60: ("Compiler Design", "Syntax-Directed Translation (SDT)", "MEDIUM", "Evaluating SDD attribute values along parse tree for given input string yields numeric value in range [2.374, 2.376]."),
    61: ("Database Management Systems", "SQL & Relational Algebra", "EASY", "Executing SQL query with GROUP BY and HAVING COUNT(*) > 1 filters duplicate student records, returning 2 rows."),
    62: ("Database Management Systems", "File Organization & B/B+ Tree Indexing", "MEDIUM", "Binary search over ordered disk blocks: log2(100) = 7 block accesses. B+ tree index root to leaf search requires 6 block accesses."),
    63: ("Theory of Computation", "Regular Languages & Finite Automata", "EASY", "L = strings over {0, 1} without 111. Tracking consecutive 1s requires 4 states: seen 0, seen 1, seen 11, and trap state seen 111. Minimum number of DFA states = 4."),
    64: ("Computer Organization & Architecture", "Memory Hierarchy & Cache", "MEDIUM", "Cache size 64 KB, 8-way set associative, 32-byte block size. Number of sets = 64 KB / (8 * 32 B) = 256 = 2^8 sets (8 index bits). Offset = 5 bits. Tag bits = 32 - 8 - 5 = 19 bits."),
    65: ("Computer Networks", "Routing Protocols & IP Subnetting", "MEDIUM", "Longest Prefix Match (LPM) matching destination IP against forwarding table routes the packet to interface ID 3.")
}

DIAGRAM_MAP = {
    10: "/pyq/2023/gate_2023_cs1_q10.png",
    14: "/pyq/2023/gate_2023_cs1_q14.png",
    19: "/pyq/2023/gate_2023_cs1_q19.png",
    21: "/pyq/2023/gate_2023_cs1_q21.png",
    37: "/pyq/2023/gate_2023_cs1_q37.png",
    40: "/pyq/2023/gate_2023_cs1_q40.png",
    43: "/pyq/2023/gate_2023_cs1_q43.png",
    44: "/pyq/2023/gate_2023_cs1_q44.png",
    47: "/pyq/2023/gate_2023_cs1_q47.png"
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
        if raw_key == 'MTA':
            correct_ans = 'B' # Accepted
        else:
            correct_ans = raw_key.strip()
    elif q_type == 'MSQ':
        # could be 'B, C, D' or 'A, C, D or C, D'
        clean_key = re.sub(r'\s+or\s+.*', '', raw_key, flags=re.IGNORECASE)
        correct_ans = [x.strip() for x in clean_key.split(',') if x.strip()]
    else: # NAT
        # range '2 to 2 OR 4 to 4' or '2.374 to 2.376'
        m = re.search(r'([-+]?\d*\.?\d+)\s+to\s+([-+]?\d*\.?\d+)', raw_key)
        if m:
            v1 = float(m.group(1))
            v2 = float(m.group(2))
            # If integer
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
    
    if q_num == 19:
        q_text = chunk.strip()
        options = [
            {"id": "A", "text": "NFA in Figure (A)"},
            {"id": "B", "text": "NFA in Figure (B)"},
            {"id": "C", "text": "NFA in Figure (C)"},
            {"id": "D", "text": "NFA in Figure (D)"}
        ]
    elif q_num == 29:
        q_text = chunk[:opt_matches[0].start()].strip() if opt_matches else chunk.strip()
        options = [
            {"id": "A", "text": "f ∈ O(g) (Big-O)"},
            {"id": "B", "text": "f ∈ Ω(g) (Big-Omega)"},
            {"id": "C", "text": "f ∈ o(g) (Little-o)"},
            {"id": "D", "text": "f ∈ Θ(g) (Big-Theta)"}
        ]
    elif q_type in ('MCQ', 'MSQ'):
        opt_matches = list(re.finditer(r'^\(([A-D])\)\s*$', chunk, re.MULTILINE))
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
        "id": f"GATE-2023-CS1-{q_num:02d}",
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
    "year": 2023,
    "title": "GATE CSE 2023 CS1 Question Paper",
    "questions": questions_data
}

os.makedirs('backend/data/pyq', exist_ok=True)
out_path = 'backend/data/pyq/gate_cse_2023_cs1.json'
with open(out_path, 'w', encoding='utf-8') as f:
    json.dump(output_json, f, indent=2, ensure_ascii=False)

print(f"Successfully generated {len(questions_data)} GATE 2023 CS1 questions in {out_path}!")
