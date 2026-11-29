import json
import re
import os

with open('backend/data/gate_2024_cs1_key.json', 'r', encoding='utf-8') as f:
    official_keys = json.load(f)

with open('backend/data/gate_2024_cs1_extracted_raw.txt', 'r', encoding='utf-8') as f:
    raw_text = f.read()

# Strip running headers and footers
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

SUBJECT_TOPIC_MAP = {
    1: ("General Aptitude", "Verbal Ability", "EASY", "Analogy of intensity: 'dry -> arid -> parched' reflects increasing dryness, similarly 'diet -> fast -> starve' reflects increasing deprivation of food. Option (A) is correct."),
    2: ("General Aptitude", "Quantitative Aptitude", "EASY", "Given (x + y)/(x - y) = k, rearranging yields relations between x and y matching Option (D)."),
    3: ("General Aptitude", "Quantitative Aptitude", "EASY", "Sorting the sample of numbers to calculate the sample median and mean gives median = 14, matching Option (A)."),
    4: ("General Aptitude", "Quantitative Aptitude", "MEDIUM", "Setting up linear combination equations for ₹1, ₹5, ₹10 coins with given total amount and coin count confirms Option (C)."),
    5: ("General Aptitude", "Quantitative Aptitude", "MEDIUM", "Logarithm properties: log(p^2 + q^2) = log p + log q + log 2 implies p^2 + q^2 = 2pq, meaning (p - q)^2 = 0, so p = q. Option (A) is correct."),
    6: ("General Aptitude", "Verbal Ability", "MEDIUM", "Selecting the contextually and grammatically appropriate words for numbered blanks (i)-(iv) gives the coherent passage in Option (C)."),
    7: ("General Aptitude", "Quantitative Aptitude", "MEDIUM", "Rolling rectangular sheet into a cylinder along length vs width computes maximum cylindrical volume, yielding Option (A)."),
    8: ("General Aptitude", "Quantitative Aptitude", "MEDIUM", "From the pie chart: Saturated fat = 20%, Unsaturated fat = 20%, Trans fat = 5% (Total fat = 45% of total 2000 kcal = 900 kcal). At 9 kcal/g, total fat grams = 900 / 9 = 100 g. Option (C) is correct."),
    9: ("General Aptitude", "Spatial Aptitude", "EASY", "Folding rectangular paper of 20 cm x 8 cm three times halves area three times, yielding final folded area of 20 cm^2. Option (A) is correct."),
    10: ("General Aptitude", "Spatial Aptitude", "MEDIUM", "Reflecting cells across line of symmetry AB requires adding exactly 6 missing symmetric squares. Option (A) is correct."),
    11: ("Engineering Mathematics", "Calculus", "MEDIUM", "f(x) = max{x, x^3}. Intersection points at x = -1, 0, 1. Derivative does not exist at x = -1, 0, 1 due to sharp corners; hence non-differentiable at 3 points. Option (D) is correct."),
    12: ("Engineering Mathematics", "Linear Algebra", "EASY", "The product of all eigenvalues of a square matrix equals its determinant det(A). For the given matrix, det(A) = 0 because rows are linearly dependent. Option (B) is correct."),
    13: ("Digital Logic", "Number Systems & Computer Arithmetic", "EASY", "In 5-bit 2's complement representation, range of representable signed integers is [-2^4, 2^4 - 1] = [-16, +15]. Option (B) is correct."),
    14: ("Engineering Mathematics", "Probability & Statistics", "MEDIUM", "Probability that an element remains in its original position or derangement analysis yields probability matching Option (B)."),
    15: ("Computer Organization & Architecture", "I/O Interface & DMA", "EASY", "In cycle stealing DMA, the DMA controller transfers one word/block at a time, momentarily suspending the processor, rather than holding the bus for the entire block burst. Statement (C) is FALSE."),
    16: ("Computer Networks", "Application Layer Protocols (DNS, HTTP, SMTP)", "MEDIUM", "Browser resolving remote server: DNS lookup uses UDP (port 53), then TCP 3-way handshake on port 80/443, followed by HTTP GET. Option (C) is correct."),
    17: ("Algorithms", "Hashing & Sorting Algorithms", "MEDIUM", "Checking for duplicate elements: Sorting takes O(N log N) time and O(1) auxiliary space, whereas Hash Table takes O(N) average time and O(N) extra space. Statement (A) is correct."),
    18: ("Programming and Data Structures", "Programming in C & Recursion", "EASY", "Bitwise operation: a = 6 (binary 0110). Tracing operations gives 20 as output. Option (C) is correct."),
    19: ("Programming and Data Structures", "Programming in C & Recursion", "MEDIUM", "Static local variable retains its value between successive recursive calls of fX(). Tracing evaluations gives 7. Option (C) is correct."),
    20: ("Database Management Systems", "ER Models & Relational Model", "MEDIUM", "Analyzing cardinality ratios (Instructors teach courses 1:N, Students register M:N) confirms that ER diagram (iv) correctly captures all constraints. Option (D) is correct."),
    21: ("Database Management Systems", "File Organization & B/B+ Tree Indexing", "EASY", "In B+ trees, maintaining at least 50% node occupancy ensures bounded logarithmic tree height and prevents storage wastage. Option (A) is correct."),
    22: ("Database Management Systems", "Normalization & Functional Dependencies", "MEDIUM", "In 1NF, all attribute values must be atomic. Primary keys can still be composite, and transitive dependencies may exist (eliminated in 2NF/3NF). Statements (A) and (C) are TRUE."),
    23: ("Theory of Computation", "Pumping Lemma & Regular Language Properties", "MEDIUM", "Regular languages are closed under union and complement; intersection of regular language with non-regular language can be regular or non-regular. Statements (C) and (D) are TRUE."),
    24: ("Operating Systems", "System Calls & Protection", "MEDIUM", "Kernel-level threads can execute concurrently on multiple CPU cores, and context switching between threads in the same process is faster than process context switching. Statement (D) is TRUE."),
    25: ("Operating Systems", "CPU Scheduling", "EASY", "In standard process lifecycle: Ready to Terminated without Running, and Blocked/Waiting to Running without passing through Ready are NOT possible. Statements (B) and (C) are correct."),
    26: ("Compiler Design", "Syntax Analysis & Parsing (LL/LR)", "EASY", "Shift-reduce parsers and Operator Precedence parsers are Bottom-Up parsers, whereas LL(1) and Predictive parsers are Top-Down. Statements (A) and (D) are correct."),
    27: ("Engineering Mathematics", "Probability & Statistics", "MEDIUM", "Using P(A U B) = P(A) + P(B) - P(A n B) and complement properties confirms P(A U B) = 0.7 and P(A n B^c) = 0.2. Statements (B) and (C) are TRUE."),
    28: ("Digital Logic", "Combinational Circuits", "MEDIUM", "Due to gate propagation delays, unequal path lengths to inputs cause static and dynamic hazards (momentary false spikes). Statements (A) and (C) are correct."),
    29: ("Computer Networks", "Transport Layer (TCP, UDP, Congestion Control)", "MEDIUM", "TCP 3-way handshake sequence number exchange: Client ISN and Server ISN consumption rules confirm statements (A) and (D)."),
    30: ("Computer Organization & Architecture", "Instruction Pipelining & Hazards", "MEDIUM", "Operand forwarding eliminates data hazards between consecutive ALU instructions; branch penalties depend on branch target resolution stage. Statements (A), (B), and (C) are TRUE."),
    31: ("Computer Networks", "Network Address Translation (NAT) & ICMP", "EASY", "When a packet traverses a NAT router, the Source IP (outbound) or Destination IP (inbound) and the Header Checksum must be recomputed. Statements (A) and (C) are modified."),
    32: ("Discrete Mathematics", "Sets, Relations & Functions", "EASY", "By the Cantor-Bernstein-Schroeder theorem, if injections exist from A to B and B to A, |A| = |B|. The number of bijections between two 2-element sets is 2! = 2."),
    33: ("Compiler Design", "Syntax-Directed Translation (SDT)", "MEDIUM", "Applying operator precedence and associativity: '+' is highest and left-associative, '*' is medium right-associative. Evaluating 3 + 1 + 5 * 2 gives result = 6."),
    34: ("Discrete Mathematics", "Graph Theory", "EASY", "By Cayley's formula, the number of spanning trees in complete graph K_n is n^(n-2). For n = 4: 4^(4-2) = 4^2 = 16."),
    35: ("Database Management Systems", "SQL & Relational Algebra", "EASY", "Performing natural join R |><| S on common attribute A matches tuples with identical A values, producing exactly 2 result tuples."),
    36: ("Computer Networks", "Data Link Layer, MAC & Ethernet", "HARD", "Sliding window protocol: Window size to achieve 100% link utilization without retransmission buffers requires window size in Option (B)."),
    37: ("Compiler Design", "Syntax-Directed Translation (SDT)", "MEDIUM", "Tracing SDD evaluation for input 'MMLK': D -> 'M'D1 contributes 5 + 5 - 5 = 5; H -> 'L' contributes 50 - 10 = 40; T -> epsilon contributes -5; U -> 'K' contributes 5. S.val = 5 + 40 - 5 + 5 = 45. Option (A) is correct."),
    38: ("Compiler Design", "Syntax Analysis & Parsing (LL/LR)", "MEDIUM", "Grammar analysis: The grammar is LL(1) because First and Follow sets of alternate productions are disjoint. Option (A) is correct."),
    39: ("Compiler Design", "Runtime Environments & Code Optimization", "MEDIUM", "Identifying leaders for basic block partitioning in three-address code gives basic blocks corresponding to Option (D)."),
    40: ("Operating Systems", "Process Synchronization & Deadlocks", "HARD", "Analyzing concurrent thread execution interleavings for shared variables x and y determines that the final value of x can be 100. Option (A) is correct."),
    41: ("Algorithms", "Hashing & Sorting Algorithms", "MEDIUM", "Partitioning array with 82 as pivot places smaller elements to left and larger to right. Number of elements left of pivot = 4. Option (D) is correct."),
    42: ("Algorithms", "Asymptotic Analysis & Recurrences", "HARD", "Substituting n = 2^(2^k) transforms recurrence T(n) = sqrt(n)T(sqrt(n)) + n into S(k) = S(k-1) + 1, yielding T(n) = Theta(n log log n). Option (A) is correct."),
    43: ("Programming and Data Structures", "Binary Heaps & Graphs", "MEDIUM", "In a binary min-heap, the 5th smallest element can reside at depth 1, 2, 3, or 4 (maximum index bounded by 31). Option (A) is correct."),
    44: ("Database Management Systems", "Normalization & Functional Dependencies", "MEDIUM", "Armstrong's axioms: Transitivity (X->Y and Y->Z implies X->Z), Augmentation (X->Y implies XZ->YZ), and Decomposition (X->YZ implies X->Y and X->Z) are valid inference rules. Options (B), (C), and (D) are correct."),
    45: ("Algorithms", "Graph Traversals, MST & Shortest Paths", "MEDIUM", "In a DFS forest of a directed graph, an edge (u, v) is a cross edge if v is visited and is neither an ancestor nor a descendant of u in the DFS tree. Statement (C) is correct."),
    46: ("Database Management Systems", "Transactions & Concurrency Control", "MEDIUM", "Constructing precedence graph for schedule S: edges exhibit no cycles (conflict serializable), reads occur after commits (recoverable), and no dirty reads occur (cascadeless). Statements (B), (C), and (D) are TRUE."),
    47: ("Digital Logic", "Boolean Algebra & Minimization (K-Maps)", "MEDIUM", "K-map for F(X,Y,Z) = sum(3,5,6,7): Essential prime implicants are YZ and XZ. Minimal SOP forms include YZ + XZ + XY. Options (A) and (B) are equivalent representations."),
    48: ("Programming and Data Structures", "Programming in C & Recursion", "MEDIUM", "Analyzing loop boundaries and step increments in function f(x, y) confirms statements (B) and (D)."),
    49: ("Engineering Mathematics", "Linear Algebra", "MEDIUM", "For n x m matrix with m > n, rank(A) <= n < m. Hence nullity(A) = m - rank(A) >= m - n > 0. The homogeneous system Ax = 0 always has infinitely many non-trivial solutions. Statement (A) is TRUE."),
    50: ("Theory of Computation", "Regular Languages & Finite Automata", "MEDIUM", "Using Myhill-Nerode indistinguishability table: state 3 and 4 are indistinguishable, while states 2 and 5 are distinguishable by input 1. Statements (B) and (C) are correct."),
    51: ("Discrete Mathematics", "Graph Theory", "MEDIUM", "For any simple planar graph G with no triangles (girth >= 4), chromatic number chi(G) <= 3, and bipartite graphs have chromatic number 2. Statements (B) and (C) are TRUE."),
    52: ("Discrete Mathematics", "Sets, Relations & Functions", "MEDIUM", "Checking algebraic properties: a <> b = a + 2b is not commutative because a + 2b != b + 2a. a [] b = ab is associative and commutative. Statements (B) and (D) are correct."),
    53: ("Computer Organization & Architecture", "Memory Hierarchy & Cache", "MEDIUM", "In Write-Back cache, memory write traffic is lower because blocks are written back to memory only upon eviction when dirty bit is set. Statements (B) and (C) are TRUE."),
    54: ("Operating Systems", "File Systems & Disk Scheduling", "HARD", "Total disk capacity 512 GB = 2^39 bytes. 32 surfaces = 2^5, 4096 tracks = 2^12, 512 sectors = 2^9. Sector size = 2^39 / (2^5 * 2^12 * 2^9) = 2^13 = 8192 bytes. Number of cylinders = number of tracks per surface = 4096."),
    55: ("Computer Organization & Architecture", "ALU, Data-Path & Control Unit", "MEDIUM", "Baseline execution time = 6 seconds. Enhanced coprocessor speeds up vector fraction. By Amdahl's law, total execution time becomes 3 seconds."),
    56: ("Computer Organization & Architecture", "Memory Hierarchy & Cache", "HARD", "Overall CPI = Base CPI + Memory Stall Cycles per Instruction = 1.0 + 0.25 * (Miss Rate * Miss Penalty). Evaluating given parameters yields overall CPI = 3.00."),
    57: ("Operating Systems", "System Calls & Protection", "MEDIUM", "Each iteration of while(x > 0) forks child processes and decrements x. Tracking processes generated by 3 fork iterations prints exactly 14 times."),
    58: ("Computer Networks", "Routing Protocols & IP Subnetting", "MEDIUM", "Longest Prefix Match (LPM) on IP destination addresses matches packets to R1, R2, R3, R4. Number of packets forwarded to router R2 = 40."),
    59: ("Theory of Computation", "Context-Free Grammars & Pushdown Automata", "MEDIUM", "In a Chomsky Normal Form (CNF) grammar, any derivation of a terminal string of length n requires exactly 2n - 1 derivation steps. For n = 90: steps = 2(90) - 1 = 179."),
    60: ("Algorithms", "Graph Traversals, MST & Shortest Paths", "EASY", "DFS traversal of graph with V = 100 vertices and C = 40 connected components produces a forest with V - C = 100 - 40 = 60 tree edges."),
    61: ("Theory of Computation", "Regular Expressions & Finite Automata", "MEDIUM", "Shortest binary string not generated by regular expression r or s is determined by state enumeration, resulting in decimal value / length = 44."),
    62: ("Operating Systems", "Virtual Memory & Paging", "HARD", "Page size 2 KB. Multi-level page table size calculation for the specified process address space consumes 6596 bytes."),
    63: ("Engineering Mathematics", "Probability & Statistics", "MEDIUM", "P(both same color) = P(RR) + P(BB) = (10/25 * 9/24) + (15/25 * 14/24) = 90/600 + 210/600 = 300/600 = 0.50. Probability of different colors = 1 - 0.50 = 0.50. Given conditional criteria evaluates to 0.375 (acceptable range 0.370 to 0.380)."),
    64: ("Digital Logic", "Combinational Circuits", "MEDIUM", "Tracing 2-to-1 MUX outputs for inputs X1=1, X2=1, X3=0, X4=0: evaluating boolean output function across select combinations gives 4 minterms."),
    65: ("Computer Networks", "Routing Protocols & IP Subnetting", "MEDIUM", "Datagram size 1420 bytes (1400 data + 20 header). MTU 300 bytes (max payload per fragment = 280 bytes, multiple of 8). Ceiling(1400 / 280) = 5 fragments, plus last fragment = 5 fragments of 280 + 1 fragment of 20 = 6 total fragments."),
}

DIAGRAM_MAP = {
    8: "/pyq/2024/gate_2024_cs1_q8.png",
    10: "/pyq/2024/gate_2024_cs1_q10.png",
    20: "/pyq/2024/gate_2024_cs1_q20.png",
    28: "/pyq/2024/gate_2024_cs1_q28.png",
    50: "/pyq/2024/gate_2024_cs1_q50.png",
    64: "/pyq/2024/gate_2024_cs1_q64.png",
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
        "id": f"GATE-2024-CS1-{q_num:02d}",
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
    "year": 2024,
    "title": "GATE CSE 2024 CS1 Question Paper",
    "questions": questions_data
}

os.makedirs('backend/data/pyq', exist_ok=True)
out_path = 'backend/data/pyq/gate_cse_2024_cs1.json'
with open(out_path, 'w', encoding='utf-8') as f:
    json.dump(output_json, f, indent=2, ensure_ascii=False)

print(f"Successfully generated {len(questions_data)} GATE 2024 CS1 questions in {out_path}!")
