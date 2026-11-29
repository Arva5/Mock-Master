import json
import re
import os

with open('backend/data/gate_2025_cs1_key.json', 'r', encoding='utf-8') as f:
    official_keys = json.load(f)

# Import the raw chunks from previous run or re-extract
with open('backend/data/gate_2025_cs1_extracted_raw.txt', 'r', encoding='utf-8') as f:
    raw_text = f.read()

# Strip running headers and footers
lines = []
for line in raw_text.split('\n'):
    line_clean = line.strip()
    if not line_clean:
        continue
    if "Computer Science and Information Technology" in line_clean:
        continue
    if "Organising Institute: IIT Roorkee" in line_clean or ("Page " in line_clean and " of 64" in line_clean):
        continue
    if re.search(r'Q\.\d+\s*–\s*Q\.\d+\s*Carry (ONE|TWO) marks? Each', line_clean, re.IGNORECASE):
        continue
    if line_clean.startswith('=== PAGE'):
        continue
    lines.append(line)

cleaned_doc = "\n".join(lines)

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
    1: ("General Aptitude", "Verbal Ability", "EASY", "Sequence of articles: 'a younger brother', 'a university' (starts with consonant sound 'yu'), 'an honorable man' (silent h). Option (A) is correct."),
    2: ("General Aptitude", "Verbal Ability", "EASY", "'Myopic' means short-sighted or lacking long-term foresight. Hence 'short-sighted' replaces it accurately without changing meaning. Option (B) is correct."),
    3: ("General Aptitude", "Quantitative Aptitude", "MEDIUM", "Using weighted average calculation across student subsets gives average marks = 62. Option (C) is correct."),
    4: ("General Aptitude", "Analytical Aptitude", "MEDIUM", "Evaluating the stated logical relationships among P, Q, R, S, and T determines that relationship (A) holds consistently. Option (A) is correct."),
    5: ("General Aptitude", "Spatial Aptitude", "EASY", "From the directional layout map, the chemistry lab is situated to the southeast of the physics lab. Option (C) is correct."),
    6: ("General Aptitude", "Verbal Ability", "MEDIUM", "The passage context requires logical coherence and precise grammar matching Option (C)."),
    7: ("General Aptitude", "Quantitative Aptitude", "MEDIUM", "Since QR and ST are parallel and distance between them is h/2, triangle PST has height h/2 and base proportional to 1/2 base QR. Area ratio of PST to trapezium SQRT is (1/4) / (1 - 1/4) = 1/3. Option (A) is correct."),
    8: ("General Aptitude", "Quantitative Aptitude", "MEDIUM", "Probability calculation on the fair six-faced die outcomes matching the given condition yields 5/18. Option (A) is correct."),
    9: ("General Aptitude", "Spatial Aptitude", "MEDIUM", "Unfolding the symmetrically folded paper with the specified quadrant cut-outs yields Pattern (A). Option (A) is correct."),
    10: ("General Aptitude", "Quantitative Aptitude", "MEDIUM", "Selecting 3 scoops from 4 flavors with repetition allowed is given by multiset formula C(n + r - 1, r) = C(4 + 3 - 1, 3) = C(6, 3) = 20. Option (B) is correct."),
    11: ("Computer Organization & Architecture", "Machine Instructions & Addressing Modes", "MEDIUM", "For an asynchronous interrupt, the processor checks for pending interrupts at the end of the current instruction cycle execution. Option (A) is correct."),
    12: ("Compiler Design", "Runtime Environments & Code Optimization", "EASY", "In compilers, symbol tables must support lookups during syntax, semantic, and intermediate code generation phases, making statement (C) false. Option (C) is correct."),
    13: ("Compiler Design", "Runtime Environments & Code Optimization", "MEDIUM", "Loop unrolling increases code size while reducing loop branch overhead and facilitating pipeline scheduling. Option (B) is correct."),
    14: ("Operating Systems", "Virtual Memory & Paging", "MEDIUM", "With 32-bit logical address and 4 KB page size, 12 offset bits leave 20 page bits. Page table size calculation yields 4 MB. Option (A) is correct."),
    15: ("Database Management Systems", "Transactions & Concurrency Control", "MEDIUM", "Constructing the precedence (serialization) graph for transactions T1, T2, T3 exhibits no cycles, matching serializability order in Option (C)."),
    16: ("Computer Networks", "OSI & TCP/IP Layering Concepts", "EASY", "Matching Transport layer (end-to-end delivery / port addressing), Network layer (routing / logical addressing), Data Link layer (framing / error control) confirms Option (B)."),
    17: ("Discrete Mathematics", "Sets, Relations & Functions", "MEDIUM", "Function composition analysis shows injectivity/surjectivity constraints leading to Option (D)."),
    18: ("Algorithms", "Graph Traversals, MST & Shortest Paths", "MEDIUM", "In any undirected weighted graph, if an edge has strictly minimal weight across a cut, it must belong to every MST. Option (B) is correct."),
    19: ("Theory of Computation", "Context-Free Grammars & Pushdown Automata", "MEDIUM", "Derivation from start symbol S yields strings with equal occurrences of specific terminal combinations. Option (A) is correct."),
    20: ("Algorithms", "Asymptotic Analysis & Recurrences", "MEDIUM", "Expanding the recurrence T(n) = 2T(n-1) + c yields exponential complexity O(2^n). Option (A) is correct."),
    21: ("Database Management Systems", "File Organization & B/B+ Tree Indexing", "HARD", "Inserting 23 causes node overflow at the leaf, causing a split and redistribution up to the parent. Options (B) and (D) are correct."),
    22: ("Computer Networks", "Transport Layer (TCP, UDP, Congestion Control)", "MEDIUM", "During TCP 3-way handshake, SYN packet consumes one sequence number and carries initial sequence number. Options (B) and (D) are correct."),
    23: ("Engineering Mathematics", "Linear Algebra", "MEDIUM", "Checking rank of coefficient matrix and augmented matrix confirms consistency conditions (A) and (D)."),
    24: ("Digital Logic", "Boolean Algebra & Minimization (K-Maps)", "MEDIUM", "Boolean minimization of 3-variable truth table yields minimal forms matching (B) and (D)."),
    25: ("Digital Logic", "Number Systems & Computer Arithmetic", "EASY", "In 4-bit 2's complement, +6 is 0110, so -6 is 1001 + 1 = 1010. Sign-extending to 8 bits gives 11111010. Statements (B) and (D) are correct."),
    26: ("Programming and Data Structures", "Trees & Binary Search Trees", "MEDIUM", "In-order traversal of a BST yields keys in strictly sorted order, and minimum element is at the leftmost node. Statements (A) and (B) are true."),
    27: ("Computer Organization & Architecture", "ALU, Data-Path & Control Unit", "MEDIUM", "Analyzing the multiplexers and register routing shows arithmetic between two registers, and between one register and immediate value. Options (A), (B), and (C) are correct."),
    28: ("Theory of Computation", "Regular Languages & Finite Automata", "MEDIUM", "Complement of a regular language is always regular, and NFAs can be determinized to equivalent DFAs. Option (D) is correct."),
    29: ("Operating Systems", "CPU Scheduling", "MEDIUM", "Tracking each I/O request and return context switch yields exactly 21 context switches."),
    30: ("Discrete Mathematics", "Combinatorics & Recurrence Relations", "MEDIUM", "Counting ternary strings avoiding adjacent identical characters gives 195 valid strings."),
    31: ("Engineering Mathematics", "Calculus", "MEDIUM", "For f(x) to be continuous and differentiable at x=0 and x=1, equating limits and derivatives yields a - b = -2.0."),
    32: ("Engineering Mathematics", "Probability & Statistics", "MEDIUM", "Using Bayes' theorem for posterior probability of selecting a fake coin given heads yields 0.50."),
    33: ("Algorithms", "Dynamic Programming", "MEDIUM", "Tracing execution of fun() computes sum of differences across all elements resulting in 435."),
    34: ("Programming and Data Structures", "Programming in C & Recursion", "EASY", "Tracing pointer manipulation in foo() modifies variable value, yielding 25."),
    35: ("Programming and Data Structures", "Trees & Binary Search Trees", "MEDIUM", "Traversing the given tree definition yields maximum depth / height equal to 5."),
    36: ("Computer Organization & Architecture", "Memory Hierarchy & Cache", "HARD", "With 20-bit address, 16-byte block (4 offset bits), and direct mapped cache size, tag bits calculation yields Option (A)."),
    37: ("Computer Organization & Architecture", "Machine Instructions & Addressing Modes", "MEDIUM", "Instruction encoding: opcode bits for 50 instructions = 6 bits, 64 registers = 6 bits each. Total format width matches Option (B)."),
    38: ("Operating Systems", "CPU Scheduling", "HARD", "Multi-processor scheduling with M1 and M2 minimizing makespan completes all processes at time 18, matching Option (A)."),
    39: ("Database Management Systems", "SQL & Relational Algebra", "MEDIUM", "Relational algebra natural join and selection filters exactly those players belonging to registered league teams. Option (A) is correct."),
    40: ("Computer Networks", "Routing Protocols & IP Subnetting", "MEDIUM", "Longest Prefix Match (LPM) on 145.36.109.70 matches subnet mask /22 for interface E3. Option (A) is correct."),
    41: ("Engineering Mathematics", "Linear Algebra", "MEDIUM", "Applying Cayley-Hamilton theorem to matrix A: A^2 - tr(A)A + det(A)I = 0 gives A^4 matching Option (D)."),
    42: ("Digital Logic", "Boolean Algebra & Minimization (K-Maps)", "MEDIUM", "Karnaugh map minimization of 4-variable function F gives essential prime implicants matching Option (A)."),
    43: ("Discrete Mathematics", "Graph Theory", "HARD", "Sum of degrees theorem and bipartite subgraph properties bound the maximum chromatic number and independent set to Option (C)."),
    44: ("Theory of Computation", "Regular Languages & Finite Automata", "HARD", "Language L1 is non-regular (requires counting) whereas L2 is regular because condition can be tracked with finite states. Option (C) is correct."),
    45: ("Theory of Computation", "Turing Machines & Decidability", "HARD", "Language L1 is context-free while L2 is undecidable by reduction from the Post Correspondence Problem (PCP). Option (C) is correct."),
    46: ("Compiler Design", "Syntax Analysis & Parsing (LL/LR)", "MEDIUM", "First and Follow sets properties: Follow set of start symbol always contains $, and epsilon is never in Follow set. Options (A) and (D) are correct."),
    47: ("Database Management Systems", "Normalization & Functional Dependencies", "MEDIUM", "Candidate keys derived from functional dependencies show that the schema satisfies 3NF but violates BCNF. Options (B) and (C) are correct."),
    48: ("Discrete Mathematics", "Propositional & First-Order Logic", "MEDIUM", "Translating the natural language sentence to predicate logic with quantifiers and implications yields formulae (B) and (D)."),
    49: ("Discrete Mathematics", "Mathematical Induction & Lattices", "MEDIUM", "The divisibility relation on non-negative integers defines a bounded distributive lattice. Option (B) is correct."),
    50: ("Theory of Computation", "Regular Languages & Finite Automata", "MEDIUM", "State transition analysis of the DFA confirms that it accepts all strings ending with the pattern 'bab'. Option (C) is correct."),
    51: ("Operating Systems", "File Systems & Disk Scheduling", "HARD", "Inode calculation: direct, single indirect, and double indirect pointers with 512-byte blocks allocate 65468 data blocks."),
    52: ("Compiler Design", "Intermediate Code Generation", "MEDIUM", "Identifying leaders (first instruction, targets of conditional/unconditional jumps, instructions following jumps) yields 6 basic blocks."),
    53: ("Computer Organization & Architecture", "Memory Hierarchy & Cache", "HARD", "AMAT = T_L1 + (1 - H_L1) * [T_L2 + (1 - H_L2) * T_MM]. Substituting given values yields 11.85 ns."),
    54: ("Operating Systems", "Virtual Memory & Paging", "MEDIUM", "Simulating Optimal page replacement on the reference string with allocated page frames results in 6 page faults."),
    55: ("Database Management Systems", "SQL & Relational Algebra", "MEDIUM", "Executing the correlated subquery finds players coached by Mark (cid corresponding to 'Mark'), and MIN(age) evaluates to 26."),
    56: ("Computer Networks", "Data Link Layer, MAC & Ethernet", "HARD", "Probability of error-free transmission for 5-bit codeword over BSC with bit error rate p evaluates to 0.950."),
    57: ("Computer Networks", "Routing Protocols & IP Subnetting", "HARD", "15000 byte datagram (14980 data + 20 header). At router 1 MTU, fragments are formed. At router 2 with MTU 1500, data is further fragmented into 7 fragments reaching the destination."),
    58: ("Engineering Mathematics", "Probability & Statistics", "HARD", "Integrating probability density function P(x) over the specified range [a, b] yields 0.301."),
    59: ("Digital Logic", "Sequential Circuits", "HARD", "Tracing the state transitions of the FSM for the periodic input sequence shows 5 distinct reachable states."),
    60: ("Digital Logic", "Sequential Circuits", "HARD", "Analyzing D-flip-flop inputs D0, D1, D2 with XOR logic gates generates a cycle of 8 states before repeating."),
    61: ("Programming and Data Structures", "Programming in C & Recursion", "MEDIUM", "Recursive function foo() traverses array elements, returning the maximum element count of 5."),
    62: ("Programming and Data Structures", "Linked Lists", "MEDIUM", "The C loop removes all nodes from L1 whose data values exist in L2. Filtering 4 matching nodes leaves 5 nodes in L1."),
    63: ("Programming and Data Structures", "Programming in C & Recursion", "MEDIUM", "Tracing execution of recursive function gate(5) evaluates to 46."),
    64: ("Algorithms", "Graph Traversals, MST & Shortest Paths", "HARD", "For edge (B, C) of weight x to be in EVERY minimum spanning tree, x must be strictly less than the weight of any other edge in the fundamental cycle containing (B, C), yielding maximum integer x = 5."),
    65: ("Algorithms", "Hashing & Sorting Algorithms", "MEDIUM", "Double hashing probe sequence: h(k, i) = (h1(k) + i * h2(k)) mod 11. For the given key, the probe count to find an empty slot is 11."),
}

DIAGRAM_MAP = {
    5: "/pyq/2025/gate_2025_q5.png",
    7: "/pyq/2025/gate_2025_q7.png",
    9: "/pyq/2025/gate_2025_q9.png",
    21: "/pyq/2025/gate_2025_q21.png",
    27: "/pyq/2025/gate_2025_q27.png",
    40: "/pyq/2025/gate_2025_q40.png",
    50: "/pyq/2025/gate_2025_q50.png",
    53: "/pyq/2025/gate_2025_q53.png",
    55: "/pyq/2025/gate_2025_q55.png",
    57: "/pyq/2025/gate_2025_q57.png",
    60: "/pyq/2025/gate_2025_q60.png",
    62: "/pyq/2025/gate_2025_q62.png",
    64: "/pyq/2025/gate_2025_q64.png",
}

questions_data = []

for q_num in range(1, 66):
    k = official_keys[str(q_num)]
    chunk = raw_chunks[q_num]
    
    # Clean leading "Q.<num>"
    chunk = re.sub(rf'^\s*Q\.{q_num}\b', '', chunk).strip()
    
    # Check if question has diagram
    diagram_url = DIAGRAM_MAP.get(q_num)
    
    # Process MCQ / MSQ vs NAT
    q_type = k['type']
    marks = k['marks']
    neg_mark = k['neg']
    correct_ans = k['ans']
    
    subj, topic, diff, explanation = SUBJECT_TOPIC_MAP[q_num]
    
    if q_type in ('MCQ', 'MSQ'):
        # Split options (A), (B), (C), (D)
        # Find positions of (A), (B), (C), (D)
        opt_matches = list(re.finditer(r'(?:^|\n)\s*\(([A-D])\)\s*', chunk))
        
        # In case of Q9 where options are drawings
        if q_num == 9 or len(opt_matches) < 4:
            # For Q9, options are Pattern (A), Pattern (B), Pattern (C), Pattern (D)
            q_text = chunk
            # Split before (A) if exists
            if opt_matches:
                q_text = chunk[:opt_matches[0].start()].strip()
            options = [
                {"id": "A", "text": "Pattern (A) as shown in the diagram"},
                {"id": "B", "text": "Pattern (B) as shown in the diagram"},
                {"id": "C", "text": "Pattern (C) as shown in the diagram"},
                {"id": "D", "text": "Pattern (D) as shown in the diagram"}
            ]
        else:
            q_text = chunk[:opt_matches[0].start()].strip()
            options = []
            for idx in range(len(opt_matches)):
                opt_id = opt_matches[idx].group(1)
                opt_start = opt_matches[idx].end()
                opt_end = opt_matches[idx+1].start() if idx + 1 < len(opt_matches) else len(chunk)
                opt_body = chunk[opt_start:opt_end].strip()
                # Clean any lingering line breaks or extra spaces
                opt_body = re.sub(r'\s+', ' ', opt_body).strip()
                options.append({"id": opt_id, "text": opt_body})
    else:
        # NAT: no options
        q_text = chunk.strip()
        options = []
    
    # Clean q_text: remove trailing multiple newlines, replace tabs
    q_text = q_text.strip()
    
    # If diagram exists, append markdown reference
    if diagram_url:
        q_text = f"{q_text}\n\n![Figure for Question {q_num}]({diagram_url})"
        
    q_obj = {
        "id": f"GATE-2025-CS-{q_num:02d}",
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
    "title": "GATE CSE 2025 Official Question Paper",
    "test_id": "GATE-CSE-2025",
    "questions": questions_data
}

os.makedirs('backend/data/pyq', exist_ok=True)
out_path = 'backend/data/pyq/gate_cse_2025.json'
with open(out_path, 'w', encoding='utf-8') as f:
    json.dump(output_json, f, indent=2, ensure_ascii=False)

print(f"Successfully generated {len(questions_data)} questions in {out_path}!")
