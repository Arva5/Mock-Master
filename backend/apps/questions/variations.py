from decimal import Decimal
from django.core.exceptions import ValidationError
from apps.exams.models import Exam, Subject, Topic
from apps.questions.models import Question, QuestionType, DifficultyLevel


VERIFIED_VARIATION_TEMPLATES = [
    {
        "source_concept": "Euler's planar graph formula (V - E + F = 2)",
        "format": "NAT",
        "subject": "Discrete Mathematics",
        "topic": "Graph Theory",
        "question_text": "A connected planar simple graph has 14 vertices and divides the plane into 10 faces (regions). What is the number of edges in this graph?",
        "options": [],
        "correct_answer": 22,
        "explanation": "Euler's planar graph theorem states V - E + F = 2. Given V = 14 and F = 10: 14 - E + 10 = 2 => 24 - E = 2 => E = 22 edges.",
        "difficulty": DifficultyLevel.MEDIUM,
        "marks": Decimal("1.00"),
        "negative_marking": Decimal("0.00"),
        "variation_type": "Numerical parameter modification (V=14, F=10)"
    },
    {
        "source_concept": "Single-level page table size calculation in virtual memory",
        "format": "NAT",
        "subject": "Operating Systems",
        "topic": "Virtual Memory & Paging",
        "question_text": "Consider a system with 32-bit virtual addresses and 8 KB page size. If each page table entry takes 4 bytes, what is the size of the single-level page table in Megabytes (MB)?",
        "options": [],
        "correct_answer": 2,
        "explanation": "Page size = 8 KB = 2^13 bytes -> Page offset = 13 bits. Number of pages = 2^(32 - 13) = 2^19 pages. Each PTE = 4 bytes = 2^2 bytes. Page table size = 2^19 * 4 bytes = 2 MB.",
        "difficulty": DifficultyLevel.HARD,
        "marks": Decimal("2.00"),
        "negative_marking": Decimal("0.00"),
        "variation_type": "Numerical parameter modification (Page size 8 KB)"
    },
    {
        "source_concept": "Binary search tree height after sequential insertions",
        "format": "NAT",
        "subject": "Programming and Data Structures",
        "topic": "Trees & Binary Search Trees",
        "question_text": "Consider a binary search tree (BST) constructed by inserting the following elements in order: 50, 25, 75, 12, 37, 62, 87, 6. What is the height of the resulting BST, where the height of a single root node is 0?",
        "options": [],
        "correct_answer": 3,
        "explanation": "Level 0: 50. Level 1: 25 (left of 50), 75 (right of 50). Level 2: 12 (left of 25), 37 (right of 25), 62 (left of 75), 87 (right of 75). Level 3: 6 (left of 12). Maximum depth is 3. Height = 3.",
        "difficulty": DifficultyLevel.MEDIUM,
        "marks": Decimal("2.00"),
        "negative_marking": Decimal("0.00"),
        "variation_type": "Numerical element sequence variation"
    },
    {
        "source_concept": "Set-associative cache memory tag bits calculation",
        "format": "MCQ",
        "subject": "Computer Organization & Architecture",
        "topic": "Memory Hierarchy & Cache",
        "question_text": "Consider an 8-way set-associative cache memory consisting of 256 blocks. The main memory address is 16 bits and the block size is 16 bytes. What is the number of bits in the TAG field?",
        "options": [
            {"id": "A", "text": "5"},
            {"id": "B", "text": "7"},
            {"id": "C", "text": "9"},
            {"id": "D", "text": "11"}
        ],
        "correct_answer": "B",
        "explanation": "Total blocks = 256. Number of sets = 256 / 8 = 32 sets -> Set index bits = log2(32) = 5 bits. Block size = 16 bytes -> Offset = log2(16) = 4 bits. Tag bits = 16 - (5 + 4) = 7 bits.",
        "difficulty": DifficultyLevel.MEDIUM,
        "marks": Decimal("1.00"),
        "negative_marking": Decimal("0.33"),
        "variation_type": "Numerical parameter modification (8-way, 256 blocks, 16B block)"
    },
    {
        "source_concept": "Relational decomposition properties in 3NF and BCNF",
        "format": "MSQ",
        "subject": "Database Management Systems",
        "topic": "Normalization & Functional Dependencies",
        "question_text": "Which of the following statements is/are TRUE regarding functional dependencies and normalization?",
        "options": [
            {"id": "A", "text": "Any binary relation (having only two attributes) is always in BCNF."},
            {"id": "B", "text": "A lossless-join and dependency-preserving decomposition into 3NF is always achievable."},
            {"id": "C", "text": "Every relation in BCNF is guaranteed to be in 3NF."},
            {"id": "D", "text": "Dependency preservation is always guaranteed in BCNF decompositions."}
        ],
        "correct_answer": ["A", "B", "C"],
        "explanation": "A is TRUE (binary relations are always in BCNF). B is TRUE (3NF synthesis algorithm guarantees both). C is TRUE (BCNF is strictly stronger than 3NF). D is FALSE (BCNF decomposition may not preserve all dependencies).",
        "difficulty": DifficultyLevel.HARD,
        "marks": Decimal("2.00"),
        "negative_marking": Decimal("0.00"),
        "variation_type": "Scenario and attribute formulation modification"
    }
]


def generate_variations_for_review():
    """
    Generate validated PYQ-inspired question variations with review metadata.
    Does not save to DB; validates against Django Question model rules.
    """
    records = []

    for idx, tmpl in enumerate(VERIFIED_VARIATION_TEMPLATES, start=1):
        # Create a mock instance to strictly test Question model validation
        mock_exam = Exam(name="Graduate Aptitude Test in Engineering - CSE", code="GATE-CSE")
        mock_subject = Subject(exam=mock_exam, name=tmpl["subject"])
        mock_topic = Topic(subject=mock_subject, name=tmpl["topic"])

        q = Question(
            subject=mock_subject,
            topic=mock_topic,
            question_text=tmpl["question_text"],
            question_type=tmpl["format"],
            options=tmpl["options"],
            correct_answer=tmpl["correct_answer"],
            explanation=tmpl["explanation"],
            difficulty=tmpl["difficulty"],
            marks=tmpl["marks"],
            negative_marking=tmpl["negative_marking"]
        )

        # Validate with Question.clean()
        q.clean()

        records.append({
            "is_variation": True,
            "variation_id": f"GATE-CSE-VAR-{idx:03d}",
            "source_pyq_concept": tmpl["source_concept"],
            "variation_type": tmpl["variation_type"],
            "review_status": "PENDING_REVIEW",
            "reviewed_by": None,
            "review_notes": "Awaiting manual verification of mathematical calculation and question clarity.",
            "question": {
                "exam": "GATE-CSE",
                "subject": tmpl["subject"],
                "topic": tmpl["topic"],
                "question_text": tmpl["question_text"],
                "question_type": tmpl["format"],
                "options": tmpl["options"],
                "correct_answer": tmpl["correct_answer"],
                "explanation": tmpl["explanation"],
                "difficulty": tmpl["difficulty"],
                "marks": float(tmpl["marks"]),
                "negative_marking": float(tmpl["negative_marking"])
            }
        })

    return records

