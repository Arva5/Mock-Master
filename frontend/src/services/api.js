const API_BASE = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000'

export async function fetchExams() {
  const res = await fetch(`${API_BASE}/api/exams/`)
  if (!res.ok) throw new Error(`Failed to fetch exams: ${res.statusText}`)
  return res.json()
}

export async function fetchMockTests(examCode = 'GATE-CSE') {
  const res = await fetch(`${API_BASE}/api/tests/?exam=${encodeURIComponent(examCode)}`)
  if (!res.ok) throw new Error(`Failed to fetch mock tests: ${res.statusText}`)
  return res.json()
}

export async function fetchMockTestDetails(testId, examCode = 'GATE-CSE') {
  const res = await fetch(`${API_BASE}/api/tests/${encodeURIComponent(testId)}/?exam=${encodeURIComponent(examCode)}`)
  if (!res.ok) throw new Error(`Failed to fetch test details: ${res.statusText}`)
  return res.json()
}

export async function startTestAttempt({ testId, examCode = 'GATE-CSE', title, durationMins, totalQuestions, testType, difficulty, resume = true }) {
  const res = await fetch(`${API_BASE}/api/tests/start/`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      test_id: testId,
      exam_code: examCode,
      title,
      duration_mins: durationMins,
      total_questions: totalQuestions,
      test_type: testType,
      difficulty,
      resume,
    }),
  })
  if (!res.ok) throw new Error(`Failed to start test attempt: ${res.statusText}`)
  return res.json()
}

export async function getTestAttempt(attemptId) {
  const res = await fetch(`${API_BASE}/api/tests/attempts/${attemptId}/`)
  if (!res.ok) throw new Error(`Failed to fetch test attempt: ${res.statusText}`)
  return res.json()
}

export async function saveTestResponse(attemptId, { questionId, responseData, status, timeRemainingSeconds }) {
  const res = await fetch(`${API_BASE}/api/tests/attempts/${attemptId}/response/`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      question_id: questionId,
      response_data: responseData,
      status,
      time_remaining_seconds: timeRemainingSeconds,
    }),
  })
  if (!res.ok) throw new Error(`Failed to save test response: ${res.statusText}`)
  return res.json()
}

export async function submitTestAttempt(attemptId, timeRemainingSeconds) {
  const res = await fetch(`${API_BASE}/api/tests/attempts/${attemptId}/submit/`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      time_remaining_seconds: timeRemainingSeconds,
    }),
  })
  if (!res.ok) throw new Error(`Failed to submit test attempt: ${res.statusText}`)
  return res.json()
}

export async function fetchTestResult(attemptId) {
  const res = await fetch(`${API_BASE}/api/tests/attempts/${attemptId}/result/`)
  if (!res.ok) throw new Error(`Failed to fetch test result: ${res.statusText}`)
  return res.json()
}

export async function fetchAttemptHistory(examOrOptions = 'GATE-CSE', testId = null, options = {}) {
  let examCode = 'GATE-CSE'
  let targetTestId = null
  let testType = null
  let date = null
  let includePractice = true

  if (typeof examOrOptions === 'object' && examOrOptions !== null) {
    examCode = examOrOptions.examCode || examOrOptions.exam || 'GATE-CSE'
    targetTestId = examOrOptions.testId || null
    testType = examOrOptions.testType || null
    date = examOrOptions.date || null
    includePractice = examOrOptions.includePractice !== undefined ? examOrOptions.includePractice : true
  } else {
    examCode = examOrOptions || 'GATE-CSE'
    targetTestId = testId
    if (typeof options === 'object') {
      testType = options.testType || null
      date = options.date || null
      includePractice = options.includePractice !== undefined ? options.includePractice : true
    }
  }

  const params = new URLSearchParams()
  if (examCode) params.append('exam', examCode)
  if (targetTestId) params.append('test_id', targetTestId)
  if (testType && testType !== 'ALL') params.append('test_type', testType)
  if (date) params.append('date', date)
  if (includePractice) params.append('include_practice', 'true')

  const res = await fetch(`${API_BASE}/api/tests/attempts/history/?${params.toString()}`)
  if (!res.ok) throw new Error(`Failed to fetch attempt history: ${res.statusText}`)
  return res.json()
}

export async function fetchExamSubjects(examCode = 'GATE-CSE') {
  const res = await fetch(`${API_BASE}/api/subjects/?exam=${encodeURIComponent(examCode)}`)
  if (!res.ok) throw new Error(`Failed to fetch subjects: ${res.statusText}`)
  return res.json()
}

export async function fetchSubjectTopics(subjectId) {
  const res = await fetch(`${API_BASE}/api/subjects/${subjectId}/topics/`)
  if (!res.ok) throw new Error(`Failed to fetch topics: ${res.statusText}`)
  return res.json()
}

export async function fetchPracticePreview({
  exam = 'GATE-CSE',
  subjects = null,
  topics = null,
  difficulty = null,
  questionType = 'ALL',
  count = 10,
}) {
  const params = new URLSearchParams()
  if (exam) params.append('exam', exam)
  if (subjects) {
    if (Array.isArray(subjects)) {
      params.append('subjects', subjects.join(','))
    } else {
      params.append('subjects', subjects)
    }
  }
  if (topics) {
    if (Array.isArray(topics)) {
      params.append('topics', topics.join(','))
    } else {
      params.append('topics', topics)
    }
  }
  if (difficulty && difficulty !== 'Mixed' && difficulty !== 'ALL') {
    params.append('difficulty', difficulty)
  }
  if (questionType && questionType !== 'ALL') {
    params.append('question_type', questionType)
  }
  if (count) params.append('count', count)

  const res = await fetch(`${API_BASE}/api/questions/practice/preview/?${params.toString()}`)
  if (!res.ok) throw new Error(`Failed to fetch practice preview: ${res.statusText}`)
  return res.json()
}

export async function startPracticeSession({
  exam = 'GATE-CSE',
  title = null,
  sessionType = 'Subject Practice',
  subjects = null,
  topics = null,
  difficulty = 'Mixed',
  questionType = 'ALL',
  count = 10,
  timeLimitMins = 0,
  excludeIds = [],
}) {
  const res = await fetch(`${API_BASE}/api/questions/practice/session/`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      exam,
      title,
      session_type: sessionType,
      subjects: Array.isArray(subjects) ? subjects.join(',') : subjects,
      topics: Array.isArray(topics) ? topics.join(',') : topics,
      difficulty,
      question_type: questionType,
      count,
      time_limit_mins: timeLimitMins,
      exclude_ids: excludeIds,
    }),
  })
  if (!res.ok) throw new Error(`Failed to start practice session: ${res.statusText}`)
  return res.json()
}

export async function evaluatePracticeQuestion({ questionId, responseData }) {
  const res = await fetch(`${API_BASE}/api/questions/practice/evaluate-question/`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      question_id: questionId,
      response_data: responseData,
    }),
  })
  if (!res.ok) throw new Error(`Failed to evaluate question: ${res.statusText}`)
  return res.json()
}

export async function completePracticeSession({
  sessionId = null,
  timeSpentSeconds = 0,
  responses = [],
}) {
  const res = await fetch(`${API_BASE}/api/questions/practice/complete/`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      session_id: sessionId,
      time_spent_seconds: timeSpentSeconds,
      responses,
    }),
  })
  if (!res.ok) throw new Error(`Failed to complete practice session: ${res.statusText}`)
  return res.json()
}

export async function fetchPracticeHistory(examCode = 'GATE-CSE') {
  const res = await fetch(`${API_BASE}/api/questions/practice/history/?exam=${encodeURIComponent(examCode)}`)
  if (!res.ok) throw new Error(`Failed to fetch practice history: ${res.statusText}`)
  return res.json()
}

export async function fetchBookmarks({
  exam = 'GATE-CSE',
  subject = null,
  topic = null,
  difficulty = null,
  questionType = null,
} = {}) {
  const params = new URLSearchParams()
  if (exam) params.append('exam', exam)
  if (subject) params.append('subject', subject)
  if (topic) params.append('topic', topic)
  if (difficulty && difficulty !== 'ALL') params.append('difficulty', difficulty)
  if (questionType && questionType !== 'ALL') params.append('question_type', questionType)

  const res = await fetch(`${API_BASE}/api/questions/bookmarks/?${params.toString()}`)
  if (!res.ok) throw new Error(`Failed to fetch bookmarks: ${res.statusText}`)
  return res.json()
}

export async function addBookmark(questionId) {
  const res = await fetch(`${API_BASE}/api/questions/bookmarks/`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ question_id: questionId }),
  })
  if (!res.ok) throw new Error(`Failed to add bookmark: ${res.statusText}`)
  return res.json()
}

export async function removeBookmark(bookmarkId) {
  const res = await fetch(`${API_BASE}/api/questions/bookmarks/${bookmarkId}/`, {
    method: 'DELETE',
  })
  if (!res.ok) throw new Error(`Failed to remove bookmark: ${res.statusText}`)
  return res.json()
}

export async function toggleBookmark(questionId) {
  const res = await fetch(`${API_BASE}/api/questions/${questionId}/bookmark/`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
  })
  if (!res.ok) throw new Error(`Failed to toggle bookmark: ${res.statusText}`)
  return res.json()
}

export async function fetchBookmarkedQuestionIds() {
  const res = await fetch(`${API_BASE}/api/questions/bookmarks/ids/`)
  if (!res.ok) throw new Error(`Failed to fetch bookmarked IDs: ${res.statusText}`)
  return res.json()
}

export async function startBookmarkPractice({
  exam = 'GATE-CSE',
  subject = null,
  topic = null,
  difficulty = null,
  count = 20,
  bookmarkIds = [],
}) {
  const res = await fetch(`${API_BASE}/api/questions/bookmarks/practice/`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      exam,
      subject,
      topic,
      difficulty,
      count,
      bookmark_ids: bookmarkIds,
    }),
  })
  if (!res.ok) throw new Error(`Failed to start bookmark practice: ${res.statusText}`)
  return res.json()
}

export async function fetchPracticeSessionResult(sessionId) {
  const res = await fetch(`${API_BASE}/api/questions/practice/session/${sessionId}/result/`)
  if (!res.ok) throw new Error(`Failed to fetch practice session result: ${res.statusText}`)
  return res.json()
}




