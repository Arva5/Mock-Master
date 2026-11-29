import { useState, useEffect, useRef, useMemo, useCallback } from 'react'
import { useLocation, useNavigate } from 'react-router-dom'
import { useExam } from '../context/ExamContext'
import {
  startTestAttempt,
  getTestAttempt,
  saveTestResponse,
  submitTestAttempt,
  fetchMockTestDetails,
} from '../services/api'
import { ExamInstructions } from '../components/exam/ExamInstructions'
import { ExamTimer } from '../components/exam/ExamTimer'
import { QuestionPalette } from '../components/exam/QuestionPalette'
import { QuestionCard } from '../components/exam/QuestionCard'
import { SubmitConfirmationModal } from '../components/exam/SubmitConfirmationModal'
import { AlertCircle, Send, Menu, X, CheckCircle, RefreshCw } from 'lucide-react'

// Robust network save with retry
async function saveWithRetry(attemptId, payload, maxRetries = 3) {
  let delay = 800
  for (let i = 0; i < maxRetries; i++) {
    try {
      return await saveTestResponse(attemptId, payload)
    } catch (err) {
      if (i === maxRetries - 1) throw err
      await new Promise((resolve) => setTimeout(resolve, delay))
      delay *= 2
    }
  }
}

export function LiveExamPage() {
  const location = useLocation()
  const navigate = useNavigate()
  const { currentExam } = useExam()

  // Selected test from state or default fallback
  const incomingTest = location.state?.test || {
    id: 'GATE-FLT-01',
    title: 'GATE CSE All-India Full-Length Mock 01',
    type: 'Full-Length',
    questions: 65,
    total_questions: 65,
    durationMins: 180,
    totalMarks: 100,
    difficulty: 'Moderate to Hard',
    overview: 'Comprehensive official simulation strictly matching official patterns and question bank contents.',
    markingScheme: '1-Mark MCQs: +1.00, -0.33 penalty. 2-Mark MCQs: +2.00, -0.66 penalty. NAT & MSQs: no negative marking.',
  }

  // Phase steps: 'INSTRUCTIONS' | 'EXAM' | 'COMPLETED'
  const [examStep, setExamStep] = useState('INSTRUCTIONS')

  // Attempt Data
  const [attemptId, setAttemptId] = useState(null)
  const [testSpecs, setTestSpecs] = useState(incomingTest)
  const [questions, setQuestions] = useState([])
  const [currentIndex, setCurrentIndex] = useState(0)
  const [responses, setResponses] = useState({})
  const [isLoading, setIsLoading] = useState(false)
  const [errorMsg, setErrorMsg] = useState(null)

  // Sync state: 'SAVED' | 'SAVING' | 'ERROR'
  const [syncStatus, setSyncStatus] = useState('SAVED')

  // Timer State
  const [secondsRemaining, setSecondsRemaining] = useState(
    (incomingTest.durationMins || 180) * 60
  )
  const timerRef = useRef(null)

  // Submission Modal State
  const [showSubmitModal, setShowSubmitModal] = useState(false)
  const [isSubmitting, setIsSubmitting] = useState(false)
  const [isSubmitted, setIsSubmitted] = useState(false)
  const [submissionResult, setSubmissionResult] = useState(null)

  // Mobile Palette Drawer Toggle
  const [showMobilePalette, setShowMobilePalette] = useState(false)

  // Active save request queue reference to prevent out-of-order race conditions
  const pendingQueueRef = useRef({})

  // 1. Interrupted Attempt Recovery or Specs Sync on Mount
  useEffect(() => {
    const testId = incomingTest.id || incomingTest.test_id || 'GATE-FLT-01'
    const storedAttemptId = localStorage.getItem(`active_exam_attempt_${testId}`)

    if (storedAttemptId) {
      setIsLoading(true)
      getTestAttempt(storedAttemptId)
        .then((data) => {
          if (data.status === 'IN_PROGRESS') {
            setAttemptId(data.attempt_id)
            setTestSpecs(data.test)
            setQuestions(data.questions || [])
            setResponses(data.responses || {})
            setSecondsRemaining(data.time_remaining_seconds)
            setExamStep('EXAM')
          } else if (data.status === 'SUBMITTED' || data.status === 'EXPIRED') {
            // If already completed, clear storage
            localStorage.removeItem(`active_exam_attempt_${testId}`)
            localStorage.removeItem(`exam_attempt_${data.attempt_id}_expiry`)
          }
        })
        .catch((err) => {
          console.error('Could not resume interrupted attempt:', err)
        })
        .finally(() => {
          setIsLoading(false)
        })
    } else {
      // Synchronize exact test specifications from server for the instructions screen
      fetchMockTestDetails(testId, currentExam?.code || 'GATE-CSE')
        .then((liveTest) => {
          if (liveTest) {
            const actualCount = liveTest.total_questions ?? liveTest.questions
            setTestSpecs((prev) => ({
              ...prev,
              ...liveTest,
              total_questions: actualCount,
              questions: actualCount,
            }))
          }
        })
        .catch(() => {})
    }
  }, [incomingTest, currentExam?.code])

  // 2. Start Test Action
  const handleStartExam = async () => {
    setIsLoading(true)
    setErrorMsg(null)

    const testId = incomingTest.id || incomingTest.test_id || 'GATE-FLT-01'
    const requestedQuestions = incomingTest.total_questions ?? incomingTest.questions ?? 65

    try {
      const data = await startTestAttempt({
        testId,
        examCode: currentExam?.code || 'GATE-CSE',
        title: incomingTest.title,
        durationMins: incomingTest.durationMins || incomingTest.duration_mins || 180,
        totalQuestions: requestedQuestions,
        testType: incomingTest.type || incomingTest.test_type || 'Full-Length',
        difficulty: incomingTest.difficulty || 'Moderate to Hard',
        resume: true,
      })

      setAttemptId(data.attempt_id)
      setTestSpecs(data.test)
      setQuestions(data.questions || [])
      setResponses(data.responses || {})

      // Persist active attempt ID for browser refresh recovery
      localStorage.setItem(`active_exam_attempt_${testId}`, String(data.attempt_id))

      // Initialize timer with local storage expiry anchor to prevent reset on refresh
      const initialRemaining = data.time_remaining_seconds || data.duration_mins * 60
      setSecondsRemaining(initialRemaining)

      const expiryTimestamp = Date.now() + initialRemaining * 1000
      localStorage.setItem(`exam_attempt_${data.attempt_id}_expiry`, String(expiryTimestamp))

      setExamStep('EXAM')
    } catch (err) {
      console.error('Error starting test attempt:', err)
      setErrorMsg('Failed to initialize test from server. Please ensure backend is running.')
    } finally {
      setIsLoading(false)
    }
  }

  // 3. Auto Submit when timer reaches zero
  const handleAutoSubmit = useCallback(async () => {
    if (isSubmitted || isSubmitting || !attemptId) return
    setIsSubmitting(true)
    setShowSubmitModal(true)

    try {
      const result = await submitTestAttempt(attemptId, 0)
      setIsSubmitted(true)
      setSubmissionResult(result)
      const testId = incomingTest.id || incomingTest.test_id || 'GATE-FLT-01'
      localStorage.removeItem(`active_exam_attempt_${testId}`)
      localStorage.removeItem(`exam_attempt_${attemptId}_expiry`)
    } catch (err) {
      console.error('Auto submission error:', err)
    } finally {
      setIsSubmitting(false)
    }
  }, [attemptId, incomingTest, isSubmitted, isSubmitting])

  // 4. Timer Countdown Engine
  useEffect(() => {
    if (examStep !== 'EXAM' || !attemptId || isSubmitted) return

    const storageKey = `exam_attempt_${attemptId}_expiry`
    const storedExpiry = localStorage.getItem(storageKey)
    const targetTime = storedExpiry
      ? parseInt(storedExpiry, 10)
      : Date.now() + secondsRemaining * 1000

    timerRef.current = setInterval(() => {
      const now = Date.now()
      const diffSeconds = Math.max(0, Math.floor((targetTime - now) / 1000))

      setSecondsRemaining(diffSeconds)

      if (diffSeconds <= 0) {
        clearInterval(timerRef.current)
        handleAutoSubmit()
      }
    }, 1000)

    return () => {
      if (timerRef.current) clearInterval(timerRef.current)
    }
  }, [examStep, attemptId, isSubmitted, handleAutoSubmit])

  // 5. Manual Submit Trigger
  const handleConfirmSubmit = async () => {
    if (isSubmitting || !attemptId) return
    setIsSubmitting(true)
    try {
      const result = await submitTestAttempt(attemptId, secondsRemaining)
      setIsSubmitted(true)
      setSubmissionResult(result)
      const testId = incomingTest.id || incomingTest.test_id || 'GATE-FLT-01'
      localStorage.removeItem(`active_exam_attempt_${testId}`)
      localStorage.removeItem(`exam_attempt_${attemptId}_expiry`)
    } catch (err) {
      console.error('Submission error:', err)
      setErrorMsg('Submission failed. Please check network and try again.')
    } finally {
      setIsSubmitting(false)
    }
  }

  // 6. Safe Queue-backed Background Dispatcher
  const dispatchResponseSave = useCallback(
    async (qId, answerData, statusName) => {
      if (!attemptId) return

      setSyncStatus('SAVING')
      pendingQueueRef.current[qId] = { answerData, statusName }

      try {
        await saveWithRetry(attemptId, {
          questionId: qId,
          responseData: answerData,
          status: statusName,
          timeRemainingSeconds: secondsRemaining,
        })
        delete pendingQueueRef.current[qId]
        setSyncStatus('SAVED')
      } catch (err) {
        console.error(`Error saving response for question ${qId}:`, err)
        setSyncStatus('ERROR')
      }
    },
    [attemptId, secondsRemaining]
  )

  // Current Question
  const currentQuestion = questions[currentIndex]
  const currentResponse = currentQuestion ? responses[currentQuestion.id] : null

  // 7. Save & Next Handler
  const handleSaveAndNext = (answer) => {
    if (!currentQuestion || isSubmitted) return

    const hasAnswer =
      answer !== null &&
      answer !== undefined &&
      (Array.isArray(answer) ? answer.length > 0 : String(answer).trim() !== '')

    const newStatus = hasAnswer ? 'ANSWERED' : 'NOT_ANSWERED'
    const finalAnswer = hasAnswer ? answer : null

    // Immediate optimistic update
    setResponses((prev) => ({
      ...prev,
      [currentQuestion.id]: {
        question_id: currentQuestion.id,
        question_order: currentIndex + 1,
        response_data: finalAnswer,
        status: newStatus,
        updated_at: new Date().toISOString(),
      },
    }))

    // Advance
    if (currentIndex < questions.length - 1) {
      setCurrentIndex(currentIndex + 1)
    }

    // Persist
    dispatchResponseSave(currentQuestion.id, finalAnswer, newStatus)
  }

  // 8. Mark for Review Handler
  const handleMarkForReview = (answer) => {
    if (!currentQuestion || isSubmitted) return

    const hasAnswer =
      answer !== null &&
      answer !== undefined &&
      (Array.isArray(answer) ? answer.length > 0 : String(answer).trim() !== '')

    const newStatus = hasAnswer ? 'ANSWERED_AND_MARKED_FOR_REVIEW' : 'MARKED_FOR_REVIEW'
    const finalAnswer = hasAnswer ? answer : null

    setResponses((prev) => ({
      ...prev,
      [currentQuestion.id]: {
        question_id: currentQuestion.id,
        question_order: currentIndex + 1,
        response_data: finalAnswer,
        status: newStatus,
        updated_at: new Date().toISOString(),
      },
    }))

    if (currentIndex < questions.length - 1) {
      setCurrentIndex(currentIndex + 1)
    }

    dispatchResponseSave(currentQuestion.id, finalAnswer, newStatus)
  }

  // 9. Clear Response Handler
  const handleClearResponse = () => {
    if (!currentQuestion || isSubmitted) return

    setResponses((prev) => ({
      ...prev,
      [currentQuestion.id]: {
        question_id: currentQuestion.id,
        question_order: currentIndex + 1,
        response_data: null,
        status: 'NOT_ANSWERED',
        updated_at: new Date().toISOString(),
      },
    }))

    dispatchResponseSave(currentQuestion.id, null, 'NOT_ANSWERED')
  }

  // 10. Direct Palette Navigation
  const handleSelectQuestion = (targetIndex) => {
    if (isSubmitted) return

    // If leaving unvisited question without an answer, mark it NOT_ANSWERED
    if (currentQuestion) {
      const currentResp = responses[currentQuestion.id]
      if (!currentResp || currentResp.status === 'NOT_VISITED') {
        setResponses((prev) => ({
          ...prev,
          [currentQuestion.id]: {
            question_id: currentQuestion.id,
            question_order: currentIndex + 1,
            response_data: null,
            status: 'NOT_ANSWERED',
            updated_at: new Date().toISOString(),
          },
        }))
        dispatchResponseSave(currentQuestion.id, null, 'NOT_ANSWERED')
      }
    }

    setCurrentIndex(targetIndex)
    setShowMobilePalette(false)
  }

  // 11. Summary Counts for Submit Modal
  const summaryCounts = useMemo(() => {
    let answered = 0
    let not_answered = 0
    let marked_for_review = 0
    let answered_and_marked_for_review = 0
    let not_visited = 0

    questions.forEach((q) => {
      const st = responses[q.id]?.status || 'NOT_VISITED'
      if (st === 'ANSWERED') answered++
      else if (st === 'NOT_ANSWERED') not_answered++
      else if (st === 'MARKED_FOR_REVIEW') marked_for_review++
      else if (st === 'ANSWERED_AND_MARKED_FOR_REVIEW') answered_and_marked_for_review++
      else not_visited++
    })

    return {
      total_questions: questions.length,
      answered,
      not_answered,
      marked_for_review,
      answered_and_marked_for_review,
      not_visited,
    }
  }, [questions, responses])

  // --- Step 1: Instructions Screen ---
  if (examStep === 'INSTRUCTIONS') {
    return (
      <div className="min-h-screen bg-[#F9F9F8] text-[#141413] px-4 py-6 font-['Plus_Jakarta_Sans']">
        {errorMsg && (
          <div className="max-w-4xl mx-auto mb-6 p-4 rounded-2xl bg-rose-50 border border-rose-200 text-rose-700 text-xs font-semibold flex items-center gap-2">
            <AlertCircle className="w-4 h-4 shrink-0" />
            <span>{errorMsg}</span>
          </div>
        )}

        <ExamInstructions
          test={testSpecs}
          examName={currentExam?.name || 'Graduate Aptitude Test in Engineering — CSE'}
          onStart={handleStartExam}
          onCancel={() => navigate('/mock-tests')}
        />
      </div>
    )
  }

  // --- Step 2: Live Examination Interface ---
  return (
    <div className="min-h-screen bg-[#F9F9F8] text-[#141413] flex flex-col font-['Plus_Jakarta_Sans'] select-none">
      {/* 1. Header Bar */}
      <header className="sticky top-0 z-40 bg-white/95 backdrop-blur-md border-b border-[#E7E7E3] px-4 sm:px-8 py-3.5 flex items-center justify-between gap-4 shadow-2xs">
        <div className="flex items-center gap-3">
          <span className="font-['Space_Grotesk'] text-base sm:text-lg font-bold text-[#141413] tracking-tight truncate max-w-xs sm:max-w-md">
            {testSpecs.test_id || testSpecs.id}: {testSpecs.title}
          </span>

          {/* Sync Status Badge */}
          {syncStatus === 'SAVING' && (
            <span className="hidden sm:inline-flex items-center gap-1.5 text-[11px] font-mono text-amber-700 bg-amber-50 px-2.5 py-0.5 rounded-full border border-amber-200">
              <RefreshCw className="w-3 h-3 animate-spin" />
              <span>Saving...</span>
            </span>
          )}
          {syncStatus === 'SAVED' && (
            <span className="hidden sm:inline-flex items-center gap-1.5 text-[11px] font-mono text-emerald-700 bg-emerald-50 px-2.5 py-0.5 rounded-full border border-emerald-200">
              <CheckCircle className="w-3 h-3" />
              <span>All Saved</span>
            </span>
          )}
          {syncStatus === 'ERROR' && (
            <span className="hidden sm:inline-flex items-center gap-1.5 text-[11px] font-mono text-rose-700 bg-rose-50 px-2.5 py-0.5 rounded-full border border-rose-200">
              <AlertCircle className="w-3 h-3" />
              <span>Sync Error (Retrying)</span>
            </span>
          )}
        </div>

        {/* Center/Right: Timer & Action Buttons */}
        <div className="flex items-center gap-3">
          <ExamTimer secondsRemaining={secondsRemaining} />

          {/* Mobile Palette Toggle */}
          <button
            type="button"
            onClick={() => setShowMobilePalette(!showMobilePalette)}
            className="lg:hidden p-2 rounded-full border border-[#D5D5CE] hover:border-[#141413] text-[#141413] transition-colors cursor-pointer"
            title="Toggle Question Palette"
          >
            {showMobilePalette ? <X className="w-4 h-4" /> : <Menu className="w-4 h-4" />}
          </button>

          {/* Submit Test Trigger */}
          <button
            type="button"
            disabled={isSubmitted || isSubmitting}
            onClick={() => setShowSubmitModal(true)}
            className="inline-flex items-center gap-1.5 px-4 sm:px-5 py-2 rounded-full bg-[#141413] hover:bg-[#FF4F17] text-white text-xs font-bold transition-all cursor-pointer shadow-xs disabled:opacity-50"
          >
            <Send className="w-3.5 h-3.5" />
            <span>Submit Test</span>
          </button>
        </div>
      </header>

      {/* 2. Main Examination Area */}
      <div className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 py-6 sm:py-8 grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
        {/* Left: Question Card */}
        <div className="lg:col-span-8 w-full">
          {currentQuestion ? (
            <QuestionCard
              question={currentQuestion}
              questionNumber={currentIndex + 1}
              totalQuestions={questions.length}
              currentResponse={currentResponse}
              onSaveAndNext={handleSaveAndNext}
              onMarkForReview={handleMarkForReview}
              onClearResponse={handleClearResponse}
              onPrevious={() => currentIndex > 0 && handleSelectQuestion(currentIndex - 1)}
              onNext={() => currentIndex < questions.length - 1 && handleSelectQuestion(currentIndex + 1)}
              isFirst={currentIndex === 0}
              isLast={currentIndex === questions.length - 1}
            />
          ) : (
            <div className="bg-white border border-[#E7E7E3] rounded-3xl p-12 text-center text-[#8C8C85]">
              No questions found for this test. Please check database question bank.
            </div>
          )}
        </div>

        {/* Right: Question Palette */}
        <div className="hidden lg:block lg:col-span-4 sticky top-20">
          <QuestionPalette
            questions={questions}
            responses={responses}
            currentIndex={currentIndex}
            onSelectQuestion={handleSelectQuestion}
          />
        </div>

        {/* Mobile Palette Overlay */}
        {showMobilePalette && (
          <div className="fixed inset-0 z-50 lg:hidden flex justify-end bg-black/40 backdrop-blur-xs">
            <div className="w-80 max-w-full bg-white h-full p-4 overflow-y-auto flex flex-col justify-between shadow-2xl">
              <div>
                <div className="flex items-center justify-between pb-4 border-b border-[#F0EFEB]">
                  <span className="font-['Space_Grotesk'] text-sm font-bold">Question Palette</span>
                  <button
                    type="button"
                    onClick={() => setShowMobilePalette(false)}
                    className="p-1.5 rounded-full hover:bg-slate-100"
                  >
                    <X className="w-5 h-5" />
                  </button>
                </div>
                <div className="pt-4">
                  <QuestionPalette
                    questions={questions}
                    responses={responses}
                    currentIndex={currentIndex}
                    onSelectQuestion={handleSelectQuestion}
                  />
                </div>
              </div>
            </div>
          </div>
        )}
      </div>

      {/* 3. Submit Confirmation Modal */}
      <SubmitConfirmationModal
        isOpen={showSubmitModal}
        onClose={() => !isSubmitted && setShowSubmitModal(false)}
        onConfirmSubmit={handleConfirmSubmit}
        isSubmitting={isSubmitting}
        summary={summaryCounts}
        isSubmitted={isSubmitted}
        submissionResult={submissionResult}
        onFinishExam={() => navigate('/mock-tests')}
        onViewResults={() => {
          const finalId = submissionResult?.attempt_id || attemptId
          if (finalId) {
            navigate(`/mock-tests/results/${finalId}`)
          } else {
            navigate('/mock-tests')
          }
        }}
      />
    </div>
  )
}
