# GATE CSE Mock Test & Practice Platform

A full-stack examination and practice platform designed for GATE Computer Science & Engineering (CSE) aspirants. The system provides a realistic GATE examination interface with comprehensive question management, official past-year questions (2021–2025) verified against final answer keys, detailed evaluations, and performance analytics.

---

## Key Features

- **Realistic GATE Examination Interface**: Full-length mock tests (65 questions, 100 marks, 180 minutes) with real-time countdown timer, question palette, status tracking (Answered, Marked for Review, Not Visited), and virtual scientific calculator integration.
- **Official PYQ Question Bank (2021–2025)**: Over 450 verified GATE CSE questions across General Aptitude and all core CS subjects, matching official final answer keys with verified answers, marks, negative marking, and detailed explanations.
- **LaTeX Math & Diagram Rendering**: Integrated KaTeX math engine supporting complex mathematical formulas, Boolean equations, complexity notations, and logic symbols alongside responsive high-resolution diagrams.
- **Interactive Lightbox Zoom**: Click-to-zoom diagram viewer with zoom in/out, 100%–300% magnification, pan/scroll, and Esc dismissal for intricate circuit schematics, DFA graphs, and multi-option figures.
- **Comprehensive Question Evaluation**:
  - **MCQ (Multiple Choice Questions)**: Single-select with negative marking (-0.33 for 1-mark, -0.66 for 2-mark questions).
  - **MSQ (Multiple Select Questions)**: Multi-select with zero partial marking as per official GATE rules.
  - **NAT (Numerical Answer Type Questions)**: Exact and tolerance-range numerical answer evaluation with zero negative marking.
- **Practice Hub & Custom Tests**: Create customized practice sessions and tests filtered by exam syllabus, subject, topic, difficulty, and question type.
- **Bookmarks & Attempt History**: Bookmark challenging questions for quick revision, inspect historical attempt scorecards, review detailed solutions, and track accuracy trends.

---

## Tech Stack

### Backend
- **Framework**: Django 5.1 & Django REST Framework (DRF)
- **Database**: SQLite (relational question bank and test attempt tracking)
- **CORS**: `django-cors-headers`
- **Testing**: Django test runner with 100+ automated test cases

### Frontend
- **Framework**: React 19 + Vite
- **Styling**: Tailwind CSS v4 (minimalist editorial design)
- **Math Rendering**: KaTeX
- **Routing & State**: React Router v7
- **Icons**: Lucide React

---

## Getting Started

### Prerequisites
- Python 3.11+
- Node.js 20+ and npm

### 1. Backend Setup

```bash
# Navigate to the backend directory
cd backend

# Create and activate a virtual environment
python -m venv venv
# On Windows:
venv\Scripts\activate
# On Linux/macOS:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run migrations
python manage.py migrate

# Seed syllabus and import questions
python manage.py seed_gate_syllabus
python manage.py import_questions backend/data/pyq/gate_cse_2021_cs1.json
# (Repeat for 2022-2025 datasets as needed)

# Start development server
python manage.py runserver
```

### 2. Frontend Setup

```bash
# Navigate to the frontend directory
cd frontend

# Install dependencies
npm install

# Start Vite development server
npm run dev
```

The frontend will be available at `http://localhost:5173` and communicate with the Django backend at `http://127.0.0.1:8000`.

---

## Running Tests

### Backend Unit & Regression Tests
```bash
cd backend
python manage.py test apps
```

### Frontend Production Build
```bash
cd frontend
npm run build
```
