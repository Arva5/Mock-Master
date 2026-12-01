import { useState, useEffect, useRef } from 'react'
import { useLocation, useNavigate, Link } from 'react-router-dom'
import { FormattedQuestionText, FormattedMathText } from '../components/common/FormattedQuestionText'
import {
  CheckCircle2,
  XCircle,
  HelpCircle,
  Clock,
  ArrowRight,
  ArrowLeft,
  RotateCcw,
  Sparkles,
  Award,
  AlertCircle,
  ChevronRight,
  Check,
  X,
  Layers,
  BookOpen,
  Bookmark,
} from 'lucide-react'
import {
  evaluatePracticeQuestion,
  completePracticeSession,
  toggleBookmark,
  fetchBookmarkedQuestionIds,
} from '../services/api'

export function PracticeSessionPage() {
  const location = useLocation()
  const navigate = useNavigate()

  const sessionData = location.state?.sessionData

  // If no session data, return to practice hub
  useEffect(() => {
    if (!sessionData || !sessionData.questions || sessionData.questions.length === 0) {
      navigate('/practice', { replace: true })
    }
  }, [sessionData, navigate])

  const questions = sessionData?.questions || []
  const sessionId = sessionData?.session_id
  const sessionTitle = sessionData?.title || 'Practice Session'
  const timeLimitMins = sessionData?.time_limit_mins || 0

  const [currentIndex, setCurrentIndex] = useState(0)
  const [userResponses, setUserResponses] = useState({}) // { [qId]: response_data }
  const [evaluations, setEvaluations] = useState({}) // { [qId]: evalData }
  const [evaluating, setEvaluating] = useState(false)
  const [evalError, setEvalError] = useState(null)

  // Timer states
  const [secondsElapsed, setSecondsElapsed] = useState(0)
  const [secondsRemaining, setSecondsRemaining] = useState(timeLimitMins > 0 ? timeLimitMins * 60 : 0)

  // Completion state
  const [isCompleted, setIsCompleted] = useState(false)
  const [completing, setCompleting] = useState(false)
  const [finalScorecard, setFinalScorecard] = useState(null)
  const [bookmarkedIds, setBookmarkedIds] = useState([])

  useEffect(() => {
    fetchBookmarkedQuestionIds()
      .then((res) => {
        if (res?.bookmarked_ids) setBookmarkedIds(res.bookmarked_ids)
      })
      .catch(() => {})
  }, [])

  const handleToggleBookmark = async (qId) => {
    if (!qId) return
    try {
      const res = await toggleBookmark(qId)
      if (res.bookmarked) {
        setBookmarkedIds((prev) => [...prev, qId])
      } else {
        setBookmarkedIds((prev) => prev.filter((id) => id !== qId))
      }
    } catch (err) {
      console.error('Failed to toggle bookmark:', err)
    }
  }

  // Timer interval
  useEffect(() => {
    if (isCompleted) return

    const timer = setInterval(() => {
      setSecondsElapsed((prev) => prev + 1)
      if (timeLimitMins > 0) {
        setSecondsRemaining((prev) => {
          if (prev <= 1) {
            clearInterval(timer)
            handleFinishSession()
            return 0
          }
          return prev - 1
        })
      }
    }, 1000)

    return () => clearInterval(timer)
  }, [isCompleted, timeLimitMins])

  if (!sessionData || questions.length === 0) {
    return null
  }

  const currentQ = questions[currentIndex]
  const currentResponse = userResponses[currentQ?.id]
  const currentEvaluation = evaluations[currentQ?.id]
  const isEvaluated = !!currentEvaluation

  // Handle Response Selection
  const handleSelectMCQ = (optionKey) => {
    if (isEvaluated) return
    setUserResponses((prev) => ({
      ...prev,
      [currentQ.id]: optionKey,
    }))
  }

  const handleToggleMSQ = (optionKey) => {
    if (isEvaluated) return
    const currentList = Array.isArray(currentResponse) ? currentResponse : []
    const updated = currentList.includes(optionKey)
      ? currentList.filter((k) => k !== optionKey)
      : [...currentList, optionKey]
    setUserResponses((prev) => ({
      ...prev,
      [currentQ.id]: updated,
    }))
  }

  const handleNATChange = (val) => {
    if (isEvaluated) return
    setUserResponses((prev) => ({
      ...prev,
      [currentQ.id]: val,
    }))
  }

  // Handle Immediate Evaluation
  const handleCheckAnswer = async () => {
    if (isEvaluated || evaluating || currentResponse === undefined || currentResponse === '') {
      return
    }

    try {
      setEvaluating(true)
      setEvalError(null)

      const evalResult = await evaluatePracticeQuestion({
        questionId: currentQ.id,
        responseData: currentResponse,
      })

      setEvaluations((prev) => ({
        ...prev,
        [currentQ.id]: evalResult,
      }))
    } catch (err) {
      console.error('Failed to evaluate question:', err)
      setEvalError(err.message || 'Could not evaluate response.')
    } finally {
      setEvaluating(false)
    }
  }

  // Handle Completion
  const handleFinishSession = async () => {
    if (completing || isCompleted) return
    try {
      setCompleting(true)

      const payloadResponses = questions.map((q) => {
        const resp = userResponses[q.id]
        return {
          question_id: q.id,
          response_data: resp !== undefined ? resp : null,
          status: resp !== undefined && resp !== '' ? 'ANSWERED' : 'NOT_ANSWERED',
        }
      })

      const res = await completePracticeSession({
        sessionId,
        timeSpentSeconds: secondsElapsed,
        responses: payloadResponses,
      })

      setFinalScorecard(res)
      setIsCompleted(true)
    } catch (err) {
      console.error('Failed to complete practice session:', err)
      alert('Error finalizing scorecard. Please try again.')
    } finally {
      setCompleting(false)
    }
  }

  // Stats calculation
  const evaluatedCount = Object.keys(evaluations).length
  const correctCount = Object.values(evaluations).filter((e) => e.is_correct).length
  const incorrectCount = Object.values(evaluations).filter((e) => e.is_correct === false).length
  const runningAccuracy =
    evaluatedCount > 0 ? Math.round((correctCount / evaluatedCount) * 100) : 0

  const formatTimer = (totalSec) => {
    const mins = Math.floor(totalSec / 60)
    const secs = totalSec % 60
    return `${String(mins).padStart(2, '0')}:${String(secs).padStart(2, '0')}`
  }

  // Render Completion Scorecard
  if (isCompleted && finalScorecard) {
    const summary = finalScorecard.summary
    return (
      <div className="max-w-4xl mx-auto space-y-8 sm:space-y-10 py-6">
        {/* Scorecard Hero */}
        <div className="bg-white border border-[#E7E7E3] rounded-[2rem] p-6 sm:p-10 relative overflow-hidden shadow-sm">
          <div className="flex flex-col md:flex-row md:items-center justify-between gap-6 pb-6 border-b border-[#E7E7E3]">
            <div>
              <span className="font-mono text-xs text-[#FF4F17] tracking-widest uppercase font-semibold">
                PRACTICE SUMMARY // COMPLETED
              </span>
              <h1 className="font-['Space_Grotesk'] text-3xl sm:text-5xl font-bold tracking-tight text-[#141413] mt-1">
                {sessionTitle}
              </h1>
              <p className="text-xs sm:text-sm text-[#6E6E67] mt-1">
                Time Spent: {formatTimer(summary.time_spent_seconds)} • Accuracy:{' '}
                <strong className="text-[#141413]">{summary.accuracy_percentage}%</strong>
              </p>
            </div>

            <div className="flex items-center gap-3">
              <Link
                to="/practice"
                className="px-5 py-2.5 rounded-full bg-[#141413] hover:bg-[#FF4F17] text-white text-xs font-bold transition-all cursor-pointer shadow-sm"
              >
                Back to Practice Hub
              </Link>
            </div>
          </div>

          {/* Metric Cards Grid */}
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 mt-6">
            <div className="p-4 rounded-xl bg-[#FAF9F6] border border-[#ECECE6]">
              <div className="text-[10px] font-mono uppercase tracking-wider text-[#6E6E67]">
                Total Questions
              </div>
              <div className="font-mono text-2xl font-bold text-[#141413] mt-1">
                {summary.total_questions}
              </div>
            </div>

            <div className="p-4 rounded-xl bg-emerald-50 border border-emerald-200">
              <div className="text-[10px] font-mono uppercase tracking-wider text-emerald-700">
                Correct Answers
              </div>
              <div className="font-mono text-2xl font-bold text-emerald-800 mt-1">
                {summary.correct_count}
              </div>
            </div>

            <div className="p-4 rounded-xl bg-rose-50 border border-rose-200">
              <div className="text-[10px] font-mono uppercase tracking-wider text-rose-700">
                Incorrect Answers
              </div>
              <div className="font-mono text-2xl font-bold text-rose-800 mt-1">
                {summary.incorrect_count}
              </div>
            </div>

            <div className="p-4 rounded-xl bg-[#FAF9F6] border border-[#ECECE6]">
              <div className="text-[10px] font-mono uppercase tracking-wider text-[#6E6E67]">
                Marks Obtained
              </div>
              <div className="font-mono text-2xl font-bold text-[#FF4F17] mt-1">
                {summary.marks_obtained}{' '}
                <span className="text-xs text-[#6E6E67]">/ {summary.total_marks_available}</span>
              </div>
            </div>
          </div>
        </div>

        {/* Question Review Section */}
        <div className="bg-white border border-[#E7E7E3] rounded-2xl p-6 sm:p-8 space-y-6">
          <div className="flex items-center justify-between">
            <h2 className="font-['Space_Grotesk'] text-xl font-bold text-[#141413]">
              Question-Wise Solutions & Review
            </h2>
            <span className="text-xs text-[#6E6E67] font-mono">
              {finalScorecard.questions.length} Items
            </span>
          </div>

          <div className="space-y-6 divide-y divide-[#E7E7E3]">
            {finalScorecard.questions.map((q, idx) => {
              const isCorrect = q.is_correct
              const isUnanswered = q.is_attempted === false || q.user_response === null

              return (
                <div key={q.question_id} className="pt-6 first:pt-0 space-y-3">
                  <div className="flex items-center justify-between gap-4">
                    <div className="flex items-center gap-2">
                      <span className="font-['Space_Grotesk'] font-bold text-sm text-[#141413]">
                        Question {idx + 1}
                      </span>
                      <span className="px-2 py-0.5 rounded text-[10px] font-mono uppercase bg-[#FAF9F6] border border-[#E7E7E3] text-[#6E6E67]">
                        {q.question_type}
                      </span>
                      <span className="text-[11px] text-[#6E6E67]">
                        {q.subject_name} • {q.topic_name}
                      </span>
                    </div>

                    <div>
                      {isCorrect ? (
                        <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-semibold bg-emerald-50 text-emerald-700 border border-emerald-200">
                          <Check className="w-3.5 h-3.5" /> Correct (+{q.marks_obtained})
                        </span>
                      ) : isUnanswered ? (
                        <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-semibold bg-zinc-100 text-zinc-600 border border-zinc-200">
                          Unanswered (0.00)
                        </span>
                      ) : (
                        <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-semibold bg-rose-50 text-rose-700 border border-rose-200">
                          <X className="w-3.5 h-3.5" /> Incorrect (-{q.negative_applied})
                        </span>
                      )}
                    </div>
                  </div>

                  {/* Question Text */}
                  <div className="text-sm text-[#141413] leading-relaxed whitespace-pre-line font-serif">
                    <FormattedQuestionText text={q.question_text} />
                  </div>

                  {/* Answers Comparison */}
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 text-xs pt-1">
                    <div className="p-3 rounded-xl bg-[#FAF9F6] border border-[#ECECE6]">
                      <div className="text-[10px] font-mono uppercase text-[#6E6E67]">
                        Your Answer
                      </div>
                      <div className="font-semibold text-[#141413] mt-0.5">
                        {q.user_response !== null
                          ? Array.isArray(q.user_response)
                            ? q.user_response.join(', ')
                            : String(q.user_response)
                          : 'None'}
                      </div>
                    </div>

                    <div className="p-3 rounded-xl bg-emerald-50/60 border border-emerald-200">
                      <div className="text-[10px] font-mono uppercase text-emerald-700">
                        Verified Correct Answer
                      </div>
                      <div className="font-semibold text-emerald-900 mt-0.5">
                        {Array.isArray(q.correct_answer)
                          ? q.correct_answer.join(', ')
                          : String(q.correct_answer)}
                      </div>
                    </div>
                  </div>

                  {/* Explanation */}
                  {q.explanation && (
                    <div className="p-4 rounded-xl bg-[#F6F5F0] border border-[#E5E4DE] text-xs space-y-1">
                      <div className="font-mono text-[10px] uppercase font-bold text-[#FF4F17]">
                        EXPLANATION
                      </div>
                      <div className="text-[#3A3A35] leading-relaxed whitespace-pre-line">
                        {q.explanation}
                      </div>
                    </div>
                  )}
                </div>
              )
            })}
          </div>
        </div>
      </div>
    )
  }

  // Active Question Runner UI
  return (
    <div className="max-w-4xl mx-auto space-y-6 py-4">
      {/* Top Runner Header */}
      <div className="bg-white border border-[#E7E7E3] rounded-2xl p-4 sm:p-5 flex flex-wrap items-center justify-between gap-4 shadow-sm">
        <div className="flex items-center gap-3">
          <Link
            to="/practice"
            className="p-2 rounded-xl text-[#6E6E67] hover:text-[#141413] hover:bg-[#FAF9F6] transition-colors"
            title="Exit Practice"
          >
            <ArrowLeft className="w-4 h-4" />
          </Link>
          <div>
            <div className="font-['Space_Grotesk'] text-sm sm:text-base font-bold text-[#141413]">
              {sessionTitle}
            </div>
            <div className="text-[11px] text-[#6E6E67]">
              Question {currentIndex + 1} of {questions.length}
            </div>
          </div>
        </div>

        {/* Live Metrics */}
        <div className="flex items-center gap-3 sm:gap-5 text-xs font-mono">
          <div className="flex items-center gap-1.5 px-3 py-1.5 rounded-full bg-[#FAF9F6] border border-[#E7E7E3]">
            <Clock className="w-3.5 h-3.5 text-[#6E6E67]" />
            <span>
              {timeLimitMins > 0 ? formatTimer(secondsRemaining) : formatTimer(secondsElapsed)}
            </span>
          </div>

          <div className="flex items-center gap-1.5 px-3 py-1.5 rounded-full bg-emerald-50 text-emerald-800 border border-emerald-200">
            <CheckCircle2 className="w-3.5 h-3.5 text-emerald-600" />
            <span>{correctCount} Correct</span>
          </div>

          {incorrectCount > 0 && (
            <div className="flex items-center gap-1.5 px-3 py-1.5 rounded-full bg-rose-50 text-rose-800 border border-rose-200">
              <XCircle className="w-3.5 h-3.5 text-rose-600" />
              <span>{incorrectCount} Wrong</span>
            </div>
          )}

          <button
            type="button"
            onClick={handleFinishSession}
            disabled={completing}
            className="px-3.5 py-1.5 rounded-full bg-[#141413] hover:bg-[#FF4F17] text-white text-xs font-sans font-bold transition-all cursor-pointer"
          >
            {completing ? 'Finishing...' : 'Finish Practice'}
          </button>
        </div>
      </div>

      {/* Question Card */}
      <div className="bg-white border border-[#E7E7E3] rounded-3xl p-6 sm:p-8 space-y-6 shadow-sm">
        {/* Meta badges */}
        <div className="flex flex-wrap items-center justify-between gap-3 pb-4 border-b border-[#E7E7E3]">
          <div className="flex items-center gap-2">
            <span className="px-2.5 py-1 rounded-md text-xs font-mono font-bold uppercase bg-[#141413] text-white">
              {currentQ.question_type}
            </span>
            <span className="px-2.5 py-1 rounded-md text-xs font-mono bg-[#FAF9F6] border border-[#E7E7E3] text-[#6E6E67]">
              +{currentQ.marks} Marks {parseFloat(currentQ.negative_marking) > 0 && ` / -${currentQ.negative_marking}`}
            </span>
            <span className="px-2.5 py-1 rounded-md text-xs font-mono uppercase bg-[#FAF9F6] border border-[#E7E7E3] text-[#6E6E67]">
              {currentQ.difficulty}
            </span>
          </div>

          <div className="flex items-center gap-3">
            <div className="text-xs text-[#6E6E67]">
              {currentQ.subject_name} {currentQ.topic_name && `• ${currentQ.topic_name}`}
            </div>

            <button
              type="button"
              onClick={() => handleToggleBookmark(currentQ.id)}
              className={`p-1.5 rounded-lg border transition-all cursor-pointer flex items-center gap-1 text-xs font-semibold ${
                bookmarkedIds.includes(currentQ.id)
                  ? 'bg-[#141413] border-[#141413] text-[#FF4F17]'
                  : 'bg-[#FAF9F6] border-[#E7E7E3] text-[#8C8C85] hover:text-[#141413]'
              }`}
              title={bookmarkedIds.includes(currentQ.id) ? 'Remove bookmark' : 'Bookmark question'}
            >
              <Bookmark
                className={`w-3.5 h-3.5 ${
                  bookmarkedIds.includes(currentQ.id) ? 'fill-current' : ''
                }`}
              />
              <span className="hidden sm:inline text-[11px]">
                {bookmarkedIds.includes(currentQ.id) ? 'Bookmarked' : 'Bookmark'}
              </span>
            </button>
          </div>
        </div>

        {/* Stimulus / Reading Comprehension Passage / DILR Caselet */}
        {currentQ.set_content && (
          <div className="p-5 sm:p-6 bg-[#FAF9F6] border border-[#E5E4DE] rounded-2xl max-h-[380px] overflow-y-auto">
            <div className="flex items-center justify-between mb-3 pb-2 border-b border-[#EAEAE5]">
              <span className="font-mono text-xs font-bold uppercase tracking-wider text-[#FF4F17]">
                {currentQ.set_title || (currentQ.set_type === 'RC' ? 'Reading Comprehension Passage' : 'Data Interpretation & Logical Reasoning Caselet')}
              </span>
              {currentQ.set_order && (
                <span className="text-xs font-mono text-[#7A7A73]">
                  Question {currentQ.set_order} of set
                </span>
              )}
            </div>
            <FormattedQuestionText
              text={currentQ.set_content}
              className="font-['Plus_Jakarta_Sans'] text-sm sm:text-base text-[#2E2E2A] leading-relaxed whitespace-pre-wrap select-text"
            />
          </div>
        )}

        {/* Question Text */}
        <div className="text-base sm:text-lg text-[#141413] leading-relaxed whitespace-pre-line font-serif font-normal">
          <FormattedQuestionText text={currentQ.question_text} />
        </div>

        {/* Question Options / Inputs */}
        <div className="space-y-3 pt-2">
          {/* MCQ Single Select */}
          {currentQ.question_type === 'MCQ' && (
            <div className="space-y-2.5">
              {currentQ.options &&
                currentQ.options.map((opt, idx) => {
                  const optKey = typeof opt === 'object' ? opt.key || opt.id : String.fromCharCode(65 + idx)
                  const optText = typeof opt === 'object' ? opt.text || opt.value : String(opt)
                  const isSelected = currentResponse === optKey

                  let optStyles = 'bg-white border-[#E7E7E3] text-[#141413] hover:border-[#141413]'
                  if (isEvaluated) {
                    const correctAns = currentEvaluation.correct_answer
                    const isThisCorrect = String(correctAns).toUpperCase() === optKey.toUpperCase()
                    if (isThisCorrect) {
                      optStyles = 'bg-emerald-50 border-emerald-500 text-emerald-950 font-semibold'
                    } else if (isSelected && !currentEvaluation.is_correct) {
                      optStyles = 'bg-rose-50 border-rose-400 text-rose-950'
                    } else {
                      optStyles = 'bg-[#FAF9F6] border-[#ECECE6] text-[#8C8C85] opacity-60'
                    }
                  } else if (isSelected) {
                    optStyles = 'bg-[#141413] border-[#141413] text-white shadow-sm'
                  }

                  return (
                    <button
                      key={optKey}
                      type="button"
                      disabled={isEvaluated}
                      onClick={() => handleSelectMCQ(optKey)}
                      className={`w-full p-4 rounded-2xl border text-left transition-all cursor-pointer flex items-center justify-between ${optStyles}`}
                    >
                      <div className="flex items-center gap-3.5">
                        <span
                          className={`w-7 h-7 rounded-lg flex items-center justify-center font-mono text-xs font-bold ${
                            isSelected && !isEvaluated
                              ? 'bg-[#FF4F17] text-white'
                              : 'bg-[#F0EFEB] text-[#141413]'
                          }`}
                        >
                          {optKey}
                        </span>
                        <span className="text-sm"><FormattedMathText text={optText} /></span>
                      </div>

                      {isEvaluated && String(currentEvaluation.correct_answer).toUpperCase() === optKey.toUpperCase() && (
                        <CheckCircle2 className="w-5 h-5 text-emerald-600 shrink-0" />
                      )}
                      {isEvaluated && isSelected && !currentEvaluation.is_correct && (
                        <XCircle className="w-5 h-5 text-rose-600 shrink-0" />
                      )}
                    </button>
                  )
                })}
            </div>
          )}

          {/* MSQ Multi Select */}
          {currentQ.question_type === 'MSQ' && (
            <div className="space-y-2.5">
              <div className="text-xs text-[#6E6E67] pb-1">
                * Select one or more options. Full marks awarded only for exact match.
              </div>
              {currentQ.options &&
                currentQ.options.map((opt, idx) => {
                  const optKey = typeof opt === 'object' ? opt.key || opt.id : String.fromCharCode(65 + idx)
                  const optText = typeof opt === 'object' ? opt.text || opt.value : String(opt)
                  const selectedArr = Array.isArray(currentResponse) ? currentResponse : []
                  const isChecked = selectedArr.includes(optKey)

                  let optStyles = 'bg-white border-[#E7E7E3] text-[#141413] hover:border-[#141413]'
                  if (isEvaluated) {
                    const correctList = Array.isArray(currentEvaluation.correct_answer)
                      ? currentEvaluation.correct_answer
                      : [currentEvaluation.correct_answer]
                    const isThisCorrect = correctList.map(String).includes(optKey)

                    if (isThisCorrect) {
                      optStyles = 'bg-emerald-50 border-emerald-500 text-emerald-950 font-semibold'
                    } else if (isChecked && !isThisCorrect) {
                      optStyles = 'bg-rose-50 border-rose-400 text-rose-950'
                    } else {
                      optStyles = 'bg-[#FAF9F6] border-[#ECECE6] text-[#8C8C85] opacity-60'
                    }
                  } else if (isChecked) {
                    optStyles = 'bg-[#FAF9F6] border-[#141413] text-[#141413] font-semibold'
                  }

                  return (
                    <button
                      key={optKey}
                      type="button"
                      disabled={isEvaluated}
                      onClick={() => handleToggleMSQ(optKey)}
                      className={`w-full p-4 rounded-2xl border text-left transition-all cursor-pointer flex items-center justify-between ${optStyles}`}
                    >
                      <div className="flex items-center gap-3.5">
                        <span className="w-7 h-7 rounded-lg flex items-center justify-center font-mono text-xs font-bold bg-[#F0EFEB] text-[#141413]">
                          {optKey}
                        </span>
                        <span className="text-sm"><FormattedMathText text={optText} /></span>
                      </div>

                      <div
                        className={`w-5 h-5 rounded border flex items-center justify-center ${
                          isChecked ? 'bg-[#141413] border-[#141413] text-white' : 'border-[#C5C5BE]'
                        }`}
                      >
                        {isChecked && <Check className="w-3.5 h-3.5" />}
                      </div>
                    </button>
                  )
                })}
            </div>
          )}

          {/* NAT / TITA Input */}
          {(currentQ.question_type === 'NAT' || currentQ.question_type === 'TITA') && (
            <div className="space-y-3 max-w-md">
              <label className="block text-xs font-mono font-bold text-[#6E6E67] uppercase tracking-wider">
                {currentQ.question_type === 'TITA' ? 'Enter Type In The Answer (TITA):' : 'Enter Numerical Answer:'}
              </label>
              <div className="flex items-center gap-3">
                <input
                  type="text"
                  disabled={isEvaluated}
                  value={currentResponse !== undefined ? currentResponse : ''}
                  onChange={(e) => handleNATChange(e.target.value)}
                  placeholder={currentQ.question_type === 'TITA' ? "e.g. 15 or 3412" : "e.g. 42 or 3.14"}
                  className="flex-1 px-4 py-3 bg-[#FAF9F6] border border-[#E7E7E3] focus:border-[#141413] focus:outline-none rounded-xl font-mono text-sm text-[#141413]"
                />
              </div>
              <div className="text-[11px] text-[#6E6E67]">
                {currentQ.question_type === 'TITA'
                  ? 'Type the numerical value or sequence. Non-MCQ / TITA questions carry no negative marking.'
                  : 'Numerical answers may be exact integers or decimal numbers within an accepted range.'}
              </div>
            </div>
          )}
        </div>

        {evalError && (
          <div className="p-3 rounded-xl bg-rose-50 border border-rose-200 text-rose-700 text-xs flex items-center gap-2">
            <AlertCircle className="w-4 h-4 shrink-0 text-rose-600" />
            <span>{evalError}</span>
          </div>
        )}

        {/* Verification & Explanation Card (Revealed immediately upon Check Answer) */}
        {isEvaluated && currentEvaluation && (
          <div className="p-5 sm:p-6 rounded-2xl bg-[#FAF9F6] border border-[#E7E7E3] space-y-4">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2">
                {currentEvaluation.is_correct ? (
                  <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-bold bg-emerald-100 text-emerald-800 border border-emerald-300">
                    <CheckCircle2 className="w-4 h-4" />
                    Correct Answer (+{currentEvaluation.marks_awarded} Marks)
                  </span>
                ) : (
                  <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-bold bg-rose-100 text-rose-800 border border-rose-300">
                    <XCircle className="w-4 h-4" />
                    Incorrect {parseFloat(currentEvaluation.negative_applied) > 0 ? `(-${currentEvaluation.negative_applied} Marks)` : '(0.00 Marks)'}
                  </span>
                )}
              </div>

              <div className="text-xs font-mono text-[#6E6E67]">
                Correct Answer:{' '}
                <strong className="text-[#141413]">
                  {Array.isArray(currentEvaluation.correct_answer)
                    ? currentEvaluation.correct_answer.join(', ')
                    : String(currentEvaluation.correct_answer)}
                </strong>
              </div>
            </div>

            {/* Explanation text */}
            {currentEvaluation.explanation && (
              <div className="space-y-1.5 pt-2 border-t border-[#ECECE6]">
                <div className="font-mono text-[10px] font-bold text-[#FF4F17] tracking-wider uppercase flex items-center gap-1">
                  <BookOpen className="w-3.5 h-3.5" />
                  <span>Step-by-Step Explanation</span>
                </div>
                <div className="text-xs sm:text-sm text-[#3A3A35] leading-relaxed whitespace-pre-line bg-white p-4 rounded-xl border border-[#E7E7E3]">
                  {currentEvaluation.explanation}
                </div>
              </div>
            )}
          </div>
        )}

        {/* Action Buttons Bar */}
        <div className="flex items-center justify-between gap-4 pt-4 border-t border-[#E7E7E3]">
          <button
            type="button"
            disabled={currentIndex === 0}
            onClick={() => setCurrentIndex((prev) => prev - 1)}
            className="px-4 py-2.5 rounded-xl border border-[#E7E7E3] hover:border-[#141413] disabled:opacity-30 disabled:cursor-not-allowed text-xs font-semibold text-[#141413] transition-all flex items-center gap-1.5 cursor-pointer"
          >
            <ArrowLeft className="w-3.5 h-3.5" />
            <span>Previous</span>
          </button>

          <div className="flex items-center gap-3">
            {!isEvaluated ? (
              <button
                type="button"
                disabled={evaluating || currentResponse === undefined || currentResponse === ''}
                onClick={handleCheckAnswer}
                className="px-6 py-2.5 rounded-xl bg-[#141413] hover:bg-[#FF4F17] disabled:opacity-40 disabled:cursor-not-allowed text-white text-xs font-bold transition-all shadow-sm flex items-center gap-2 cursor-pointer"
              >
                {evaluating ? (
                  <span>Checking...</span>
                ) : (
                  <>
                    <Sparkles className="w-3.5 h-3.5" />
                    <span>Check Answer</span>
                  </>
                )}
              </button>
            ) : null}

            {currentIndex < questions.length - 1 ? (
              <button
                type="button"
                onClick={() => setCurrentIndex((prev) => prev + 1)}
                className="px-5 py-2.5 rounded-xl bg-[#FAF9F6] hover:bg-[#141413] text-[#141413] hover:text-white border border-[#E7E7E3] hover:border-[#141413] text-xs font-bold transition-all flex items-center gap-1.5 cursor-pointer"
              >
                <span>Next Question</span>
                <ArrowRight className="w-3.5 h-3.5" />
              </button>
            ) : (
              <button
                type="button"
                onClick={handleFinishSession}
                className="px-6 py-2.5 rounded-xl bg-[#FF4F17] hover:bg-[#e03f0b] text-white text-xs font-bold transition-all shadow-sm flex items-center gap-1.5 cursor-pointer"
              >
                <Award className="w-3.5 h-3.5" />
                <span>Finish Practice</span>
              </button>
            )}
          </div>
        </div>
      </div>

      {/* Question Palette Carousel */}
      <div className="bg-white border border-[#E7E7E3] rounded-2xl p-4 sm:p-5 space-y-3">
        <div className="flex items-center justify-between text-xs">
          <span className="font-['Space_Grotesk'] font-bold text-[#141413]">
            Question Navigation Palette
          </span>
          <span className="text-[#6E6E67] font-mono">
            {evaluatedCount} of {questions.length} Checked
          </span>
        </div>

        <div className="flex flex-wrap gap-2">
          {questions.map((q, idx) => {
            const isCurr = idx === currentIndex
            const ev = evaluations[q.id]
            let color = 'bg-[#FAF9F6] border-[#E7E7E3] text-[#6E6E67]'

            if (ev) {
              color = ev.is_correct
                ? 'bg-emerald-500 border-emerald-500 text-white font-bold'
                : 'bg-rose-500 border-rose-500 text-white font-bold'
            } else if (userResponses[q.id] !== undefined && userResponses[q.id] !== '') {
              color = 'bg-[#141413] border-[#141413] text-white'
            }

            return (
              <button
                key={q.id}
                type="button"
                onClick={() => setCurrentIndex(idx)}
                className={`w-9 h-9 rounded-xl border text-xs font-mono transition-all cursor-pointer flex items-center justify-center ${color} ${
                  isCurr ? 'ring-2 ring-[#FF4F17] ring-offset-2' : ''
                }`}
              >
                {idx + 1}
              </button>
            )
          })}
        </div>
      </div>
    </div>
  )
}

