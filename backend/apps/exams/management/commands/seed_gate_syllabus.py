from django.core.management.base import BaseCommand
from django.db import transaction
from apps.exams.models import Exam, Subject, Topic


GATE_CSE_SYLLABUS = [
    {
        "name": "General Aptitude",
        "code": "GA",
        "order": 1,
        "description": "General Aptitude component covering verbal, quantitative, analytical, and spatial skills.",
        "topics": [
            "Verbal Ability",
            "Quantitative Aptitude",
            "Analytical Aptitude",
            "Spatial Aptitude"
        ]
    },
    {
        "name": "Engineering Mathematics",
        "code": "EM",
        "order": 2,
        "description": "Mathematical foundations for computer science including linear algebra, calculus, and probability.",
        "topics": [
            "Linear Algebra",
            "Calculus",
            "Probability & Statistics"
        ]
    },
    {
        "name": "Discrete Mathematics",
        "code": "DM",
        "order": 3,
        "description": "Formal structures and mathematical reasoning for computation.",
        "topics": [
            "Propositional & First-Order Logic",
            "Sets, Relations & Functions",
            "Combinatorics & Recurrence Relations",
            "Graph Theory",
            "Mathematical Induction & Lattices"
        ]
    },
    {
        "name": "Digital Logic",
        "code": "DL",
        "order": 4,
        "description": "Fundamentals of boolean algebra, logic gates, and circuit synthesis.",
        "topics": [
            "Boolean Algebra & Minimization (K-Maps)",
            "Combinational Circuits",
            "Sequential Circuits",
            "Number Systems & Computer Arithmetic"
        ]
    },
    {
        "name": "Computer Organization & Architecture",
        "code": "COA",
        "order": 5,
        "description": "Hardware architecture, CPU pipelining, and memory hierarchy.",
        "topics": [
            "Machine Instructions & Addressing Modes",
            "ALU, Data-Path & Control Unit",
            "Instruction Pipelining & Hazards",
            "Memory Hierarchy & Cache",
            "I/O Interface & DMA"
        ]
    },
    {
        "name": "Programming and Data Structures",
        "code": "PDS",
        "order": 6,
        "description": "C programming paradigms, recursion, linear and non-linear data structures.",
        "topics": [
            "Programming in C & Recursion",
            "Arrays, Stacks & Queues",
            "Linked Lists",
            "Trees & Binary Search Trees",
            "Binary Heaps & Graphs"
        ]
    },
    {
        "name": "Algorithms",
        "code": "ALGO",
        "order": 7,
        "description": "Algorithmic design paradigms, asymptotic analysis, and graph algorithms.",
        "topics": [
            "Asymptotic Analysis & Recurrences",
            "Divide-and-Conquer Algorithms",
            "Greedy Algorithms",
            "Dynamic Programming",
            "Graph Traversals, MST & Shortest Paths",
            "Hashing & Sorting Algorithms"
        ]
    },
    {
        "name": "Theory of Computation",
        "code": "TOC",
        "order": 8,
        "description": "Formal languages, automata theory, and computability.",
        "topics": [
            "Regular Expressions & Finite Automata",
            "Context-Free Grammars & Pushdown Automata",
            "Pumping Lemma & Regular Language Properties",
            "Turing Machines & Decidability"
        ]
    },
    {
        "name": "Compiler Design",
        "code": "CD",
        "order": 9,
        "description": "Lexical analysis, syntax parsing, semantic analysis, and optimization.",
        "topics": [
            "Lexical Analysis & Parsing",
            "Syntax Analysis & Parsing (LL/LR)",
            "Syntax-Directed Translation (SDT)",
            "Intermediate Code Generation",
            "Runtime Environments & Code Optimization"
        ]
    },
    {
        "name": "Operating Systems",
        "code": "OS",
        "order": 10,
        "description": "Concurrency, scheduling, memory virtualization, and storage management.",
        "topics": [
            "CPU Scheduling",
            "Process Synchronization & Deadlocks",
            "Virtual Memory & Paging",
            "File Systems & Disk Scheduling",
            "System Calls & Protection"
        ]
    },
    {
        "name": "Database Management Systems",
        "code": "DBMS",
        "order": 11,
        "description": "Relational algebra, SQL, database normalization, and transaction ACID properties.",
        "topics": [
            "ER Models & Relational Model",
            "SQL & Relational Algebra",
            "Normalization & Functional Dependencies",
            "Transactions & Concurrency Control",
            "File Organization & B/B+ Tree Indexing"
        ]
    },
    {
        "name": "Computer Networks",
        "code": "CN",
        "order": 12,
        "description": "OSI/TCP-IP networking stack, IP addressing, routing, and transport protocols.",
        "topics": [
            "OSI & TCP/IP Layering Concepts",
            "Data Link Layer, MAC & Ethernet",
            "Routing Protocols & IP Subnetting",
            "Network Address Translation (NAT) & ICMP",
            "Transport Layer (TCP, UDP, Congestion Control)",
            "Application Layer Protocols (DNS, HTTP, SMTP)"
        ]
    }
]


class Command(BaseCommand):
    help = "Idempotently seed standard syllabus subjects and topics for an examination (default: GATE-CSE)."

    def add_arguments(self, parser):
        parser.add_argument(
            '--exam',
            type=str,
            default='GATE-CSE',
            help="Exam code identifier (default: GATE-CSE)."
        )
        parser.add_argument(
            '--exam-name',
            type=str,
            default='Graduate Aptitude Test in Engineering - CSE',
            help="Full examination name."
        )

    def handle(self, *args, **options):
        exam_code = options['exam'].strip().upper()
        exam_name = options['exam_name'].strip()

        self.stdout.write(f"Seeding syllabus for exam: {exam_name} ({exam_code})...")

        with transaction.atomic():
            exam, _ = Exam.objects.update_or_create(
                code=exam_code,
                defaults={
                    'name': exam_name,
                    'description': f"Official curriculum specification for {exam_code}.",
                    'is_active': True
                }
            )

            subjects_created = 0
            subjects_updated = 0
            topics_created = 0
            topics_updated = 0

            for sub_data in GATE_CSE_SYLLABUS:
                subject, sub_created = Subject.objects.update_or_create(
                    exam=exam,
                    name=sub_data['name'],
                    defaults={
                        'code': sub_data.get('code', ''),
                        'order': sub_data.get('order', 0),
                        'description': sub_data.get('description', ''),
                        'is_active': True
                    }
                )
                if sub_created:
                    subjects_created += 1
                else:
                    subjects_updated += 1

                for t_idx, topic_name in enumerate(sub_data.get('topics', []), start=1):
                    _, t_created = Topic.objects.update_or_create(
                        subject=subject,
                        name=topic_name,
                        defaults={
                            'order': t_idx,
                            'is_active': True
                        }
                    )
                    if t_created:
                        topics_created += 1
                    else:
                        topics_updated += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Syllabus seeded successfully for {exam.code}:\n"
                f"  Subjects : {subjects_created} created, {subjects_updated} updated\n"
                f"  Topics   : {topics_created} created, {topics_updated} updated\n"
                f"  Total Subjects in Exam: {exam.subjects.count()}\n"
            )
        )

