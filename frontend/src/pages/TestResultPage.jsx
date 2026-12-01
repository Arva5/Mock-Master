import { useState, useEffect, useMemo } from 'react'
import { useParams, useNavigate, Link } from 'react-router-dom'
import { FormattedQuestionText, FormattedMathText } from '../components/common/FormattedQuestionText'
import {
  Award,
  Target,
  Clock,
  CheckCircle2,
  XCircle,
  MinusCircle,
  ChevronLeft,
  ChevronRight,
  ArrowLeft,
  RotateCcw,
  History,
  AlertTriangle,
  FileText,
  BarChart2,
  Bookmark,
} from 'lucide-react'
import { fetchTestResult, toggleBookmark, fetchBookmarkedQuestionIds } from '../services/api'

function formatSeconds(totalSeconds) {
  if (!totalSeconds || totalSeconds <= 0) return '0s'
  const hrs = Math.floor(totalSeconds / 3600)
  const mins = Math.floor((totalSeconds % 3600) / 60)
  const secs = Math.floor(totalSeconds % 60)
  const parts = []
  if (hrs > 0) parts.push(`${hrs}h`)
  if (mins > 0 || hrs > 0) parts.push(`${mins}m`)
  parts.push(`${secs}s`)
  return parts.join(' ')
}

export function TestResultPage() {
  const { attemptId } = useParams()
  const navigate = useNavigate()

  const [resultData, setResultData] = useState(null)
  const [isLoading, setIsLoading] = useState(true)
  const [errorMsg, setErrorMsg] = useState(null)

  // Question review state
  const [currentQuestionIndex, setCurrentQuestionIndex] = useState(0)
  const [statusFilter, setStatusFilter] = useState('ALL') // 'ALL' | 'CORRECT' | 'INCORRECT' | 'UNANSWERED'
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

  useEffect(() => {
    if (!attemptId) return
    setIsLoading(true)
    setErrorMsg(null)

    fetchTestResult(attemptId)
      .then((data) => {
        setResultData(data)
      })
      .catch((err) => {
        console.error('Failed to load test result:', err)
        setErrorMsg(err.message || 'Could not load test results.')
      })
      .finally(() => {
        setIsLoading(false)
      })
  }, [attemptId])

  // Filtered questions list
  const filteredQuestions = useMemo(() => {
    if (!resultData?.questions) return []
    return resultData.questions.filter((q) => {
      if (statusFilter === 'CORRECT') return q.is_correct === true
      if (statusFilter === 'INCORRECT') return q.is_correct === false
      if (statusFilter === 'UNANSWERED') return q.is_attempted === false
      return true
    })
  }, [resultData, statusFilter])

  // Selected question in review
  const currentQuestion = filteredQuestions[currentQuestionIndex] || filteredQuestions[0]

  if (isLoading) {
    return (
      <div className="min-h-[70vh] flex flex-col items-center justify-center p-6 text-center space-y-4">
        <div className="w-10 h-10 border-4 border-[#141413] border-t-transparent rounded-full animate-spin" />
        <p className="font-mono text-xs uppercase tracking-widest text-[#8C8C85]">
          Calculating score and compiling review...
        </p>
      </div>
    )
  }

  if (errorMsg || !resultData) {
    return (
      <div className="max-w-2xl mx-auto my-12 bg-white border border-[#E7E7E3] rounded-3xl p-8 text-center space-y-5">
        <div className="w-12 h-12 rounded-full bg-rose-50 text-rose-600 flex items-center justify-center mx-auto">
          <AlertTriangle className="w-6 h-6" />
        </div>
        <h2 className="font-['Space_Grotesk'] text-2xl font-bold text-[#141413]">
          Unable to Load Results
        </h2>
        <p className="text-sm text-[#6E6E67]">{errorMsg || 'Examination attempt was not found.'}</p>
        <div className="pt-2 flex justify-center gap-3">
          <button
            type="button"
            onClick={() => navigate('/mock-tests')}
            className="px-5 py-2.5 rounded-full bg-[#141413] text-white text-xs font-bold hover:bg-[#FF4F17] transition-colors"
          >
            Back to Mock Tests
          </button>
        </div>
      </div>
    )
  }

  const { test, summary, time_analysis, subject_analysis, questions } = resultData
  const submittedAtFormatted = resultData.completed_at
    ? new Date(resultData.completed_at).toLocaleString('en-US', {
        dateStyle: 'medium',
        timeStyle: 'short',
      })
    : 'N/A'

  return (
    <div className="space-y-8 sm:space-y-12">
      {/* 1. Header & Navigation Bar */}
      <div className="bg-white border border-[#E7E7E3] rounded-[2rem] p-6 sm:p-10 relative overflow-hidden">
        <div className="flex flex-col md:flex-row md:items-end justify-between gap-6 relative z-10">
          <div>
            <div className="flex items-center gap-2 mb-2">
              <span className="font-mono text-[11px] text-[#FF4F17] tracking-widest uppercase font-semibold">
                EXAMINATION SCORECARD //
              </span>
              <span className="px-2 py-0.5 rounded-full text-[10px] font-mono font-bold bg-emerald-50 text-emerald-700 border border-emerald-200">
                {resultData.status}
              </span>
            </div>
            <h1 className="font-['Space_Grotesk'] text-3xl sm:text-5xl font-bold tracking-tight text-[#141413]">
              {test?.title || `Mock Test #${resultData.attempt_id}`}
            </h1>
            <p className="text-xs sm:text-sm text-[#6E6E67] mt-1 font-mono">
              Submitted on {submittedAtFormatted} • Test Code: {test?.test_id || 'N/A'}
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-3">
            <Link
              to="/mock-tests/history"
              className="inline-flex items-center gap-1.5 px-4 py-2 rounded-full border border-[#D5D5CE] hover:border-[#141413] text-xs font-bold text-[#141413] transition-colors"
            >
              <History className="w-3.5 h-3.5" />
              <span>All Attempts</span>
            </Link>

            <Link
              to="/mock-tests"
              className="inline-flex items-center gap-1.5 px-4 py-2 rounded-full bg-[#141413] hover:bg-[#FF4F17] text-white text-xs font-bold transition-all shadow-xs"
            >
              <ArrowLeft className="w-3.5 h-3.5" />
              <span>Back to Catalog</span>
            </Link>
          </div>
        </div>
      </div>

      {/* 2. Primary KPI Cards */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4 sm:gap-6">
        {/* Marks Scored */}
        <div className="bg-white border border-[#E7E7E3] rounded-3xl p-5 sm:p-7 flex flex-col justify-between">
          <div className="flex items-center justify-between text-[#8C8C85]">
            <span className="text-[11px] font-mono uppercase tracking-wider">Marks Scored</span>
            <Award className="w-4 h-4 text-[#FF4F17]" />
          </div>
          <div className="mt-3">
            <div className="font-['Space_Grotesk'] text-3xl sm:text-4xl font-bold text-[#141413]">
              {summary.marks_obtained}
              <span className="text-sm sm:text-base font-normal text-[#8C8C85]">
                {' '}
                / {summary.total_marks_available}
              </span>
            </div>
            <p className="text-xs text-[#6E6E67] mt-1">
              Out of {summary.total_questions} total questions
            </p>
          </div>
        </div>

        {/* Accuracy */}
        <div className="bg-white border border-[#E7E7E3] rounded-3xl p-5 sm:p-7 flex flex-col justify-between">
          <div className="flex items-center justify-between text-[#8C8C85]">
            <span className="text-[11px] font-mono uppercase tracking-wider">Accuracy</span>
            <Target className="w-4 h-4 text-emerald-600" />
          </div>
          <div className="mt-3">
            <div className="font-['Space_Grotesk'] text-3xl sm:text-4xl font-bold text-[#141413]">
              {summary.accuracy_percentage}%
            </div>
            <p className="text-xs text-[#6E6E67] mt-1">
              {summary.correct_count} correct / {summary.attempted_count} attempted
            </p>
          </div>
        </div>

        {/* Question Breakdown */}
        <div className="bg-white border border-[#E7E7E3] rounded-3xl p-5 sm:p-7 flex flex-col justify-between">
          <div className="flex items-center justify-between text-[#8C8C85]">
            <span className="text-[11px] font-mono uppercase tracking-wider">Response Split</span>
            <FileText className="w-4 h-4 text-purple-600" />
          </div>
          <div className="mt-2 space-y-1 text-xs font-mono">
            <div className="flex justify-between">
              <span className="text-emerald-700 flex items-center gap-1">
                <span className="w-1.5 h-1.5 rounded-full bg-emerald-600" /> Correct
              </span>
              <span className="font-bold text-[#141413]">{summary.correct_count}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-rose-700 flex items-center gap-1">
                <span className="w-1.5 h-1.5 rounded-full bg-rose-600" /> Incorrect
              </span>
              <span className="font-bold text-[#141413]">{summary.incorrect_count}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-[#8C8C85] flex items-center gap-1">
                <span className="w-1.5 h-1.5 rounded-full bg-slate-300" /> Unanswered
              </span>
              <span className="font-bold text-[#141413]">{summary.unanswered_count}</span>
            </div>
          </div>
        </div>

        {/* Time Spent */}
        <div className="bg-white border border-[#E7E7E3] rounded-3xl p-5 sm:p-7 flex flex-col justify-between">
          <div className="flex items-center justify-between text-[#8C8C85]">
            <span className="text-[11px] font-mono uppercase tracking-wider">Time Analysis</span>
            <Clock className="w-4 h-4 text-blue-600" />
          </div>
          <div className="mt-3">
            <div className="font-['Space_Grotesk'] text-2xl sm:text-3xl font-bold text-[#141413]">
              {formatSeconds(time_analysis?.total_time_spent_seconds)}
            </div>
            <div className="text-[11px] text-[#6E6E67] mt-1 space-y-0.5">
              <div>Pace: ~{formatSeconds(time_analysis?.avg_time_per_attempted_seconds)} / attempted</div>
              <div>Remaining: {formatSeconds(time_analysis?.time_remaining_seconds)}</div>
            </div>
          </div>
        </div>
      </div>

      {/* 3. Subject-Wise Performance Breakdown */}
      {subject_analysis && subject_analysis.length > 0 && (
        <div className="bg-white border border-[#E7E7E3] rounded-3xl p-6 sm:p-8 space-y-5">
          <div className="flex items-center justify-between border-b border-[#F0EFEB] pb-4">
            <div>
              <h2 className="font-['Space_Grotesk'] text-lg sm:text-xl font-bold text-[#141413]">
                Subject-Wise Performance
              </h2>
              <p className="text-xs text-[#7A7A73]">
                Performance evaluated strictly from database attempt responses
              </p>
            </div>
            <span className="font-mono text-xs text-[#8C8C85]">
              {subject_analysis.length} Subjects Evaluated
            </span>
          </div>

          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs font-mono">
              <thead>
                <tr className="border-b border-[#EAEAE5] text-[#8C8C85] uppercase text-[10px] tracking-wider">
                  <th className="py-2.5 pr-4 font-semibold">Subject</th>
                  <th className="py-2.5 px-3 text-center font-semibold">Attempted</th>
                  <th className="py-2.5 px-3 text-center font-semibold">Correct</th>
                  <th className="py-2.5 px-3 text-center font-semibold">Incorrect</th>
                  <th className="py-2.5 px-3 text-right font-semibold">Marks</th>
                  <th className="py-2.5 pl-4 text-right font-semibold">Accuracy</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[#F2F2ED]">
                {subject_analysis.map((sub, idx) => (
                  <tr key={idx} className="hover:bg-[#FAF9F6] transition-colors">
                    <td className="py-3 pr-4 font-sans font-medium text-[#141413]">
                      <div className="flex items-center gap-2">
                        <span>{sub.subject_name}</span>
                        {sub.is_weak && (
                          <span className="px-2 py-0.5 rounded-full text-[9px] font-mono font-bold bg-rose-50 text-rose-700 border border-rose-200">
                            Needs Attention
                          </span>
                        )}
                      </div>
                    </td>
                    <td className="py-3 px-3 text-center text-[#54544E]">
                      {sub.attempted_count} / {sub.total_questions}
                    </td>
                    <td className="py-3 px-3 text-center text-emerald-700 font-bold">
                      {sub.correct_count}
                    </td>
                    <td className="py-3 px-3 text-center text-rose-700 font-bold">
                      {sub.incorrect_count}
                    </td>
                    <td className="py-3 px-3 text-right font-bold text-[#141413]">
                      {sub.marks_obtained}
                    </td>
                    <td className="py-3 pl-4 text-right">
                      <div className="flex items-center justify-end gap-2">
                        <span className="font-bold text-[#141413]">
                          {sub.accuracy_percentage}%
                        </span>
                        <div className="w-16 bg-[#EAEAE5] h-1.5 rounded-full overflow-hidden hidden sm:block">
                          <div
                            className={`h-1.5 rounded-full ${
                              sub.accuracy_percentage >= 70
                                ? 'bg-emerald-500'
                                : sub.accuracy_percentage >= 40
                                ? 'bg-amber-500'
                                : 'bg-rose-500'
                            }`}
                            style={{ width: `${Math.min(100, Math.max(0, sub.accuracy_percentage))}%` }}
                          />
                        </div>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* 4. Question-Wise Review Section */}
      <div className="space-y-6">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div>
            <h2 className="font-['Space_Grotesk'] text-xl sm:text-2xl font-bold text-[#141413]">
              Question-Wise Detailed Review
            </h2>
            <p className="text-xs text-[#6E6E67]">
              Step-by-step solutions, correct options, and penalty evaluations
            </p>
          </div>

          {/* Filter Pills */}
          <div className="flex flex-wrap items-center gap-1.5 font-mono text-xs">
            <button
              type="button"
              onClick={() => {
                setStatusFilter('ALL')
                setCurrentQuestionIndex(0)
              }}
              className={`px-3 py-1.5 rounded-full transition-colors ${
                statusFilter === 'ALL'
                  ? 'bg-[#141413] text-white font-bold'
                  : 'bg-white border border-[#E7E7E3] text-[#54544E] hover:border-[#141413]'
              }`}
            >
              All ({questions.length})
            </button>
            <button
              type="button"
              onClick={() => {
                setStatusFilter('CORRECT')
                setCurrentQuestionIndex(0)
              }}
              className={`px-3 py-1.5 rounded-full transition-colors flex items-center gap-1 ${
                statusFilter === 'CORRECT'
                  ? 'bg-emerald-600 text-white font-bold'
                  : 'bg-white border border-[#E7E7E3] text-emerald-700 hover:border-emerald-600'
              }`}
            >
              <CheckCircle2 className="w-3.5 h-3.5" />
              <span>Correct ({summary.correct_count})</span>
            </button>
            <button
              type="button"
              onClick={() => {
                setStatusFilter('INCORRECT')
                setCurrentQuestionIndex(0)
              }}
              className={`px-3 py-1.5 rounded-full transition-colors flex items-center gap-1 ${
                statusFilter === 'INCORRECT'
                  ? 'bg-rose-600 text-white font-bold'
                  : 'bg-white border border-[#E7E7E3] text-rose-700 hover:border-rose-600'
              }`}
            >
              <XCircle className="w-3.5 h-3.5" />
              <span>Incorrect ({summary.incorrect_count})</span>
            </button>
            <button
              type="button"
              onClick={() => {
                setStatusFilter('UNANSWERED')
                setCurrentQuestionIndex(0)
              }}
              className={`px-3 py-1.5 rounded-full transition-colors flex items-center gap-1 ${
                statusFilter === 'UNANSWERED'
                  ? 'bg-[#7A7A73] text-white font-bold'
                  : 'bg-white border border-[#E7E7E3] text-[#7A7A73] hover:border-[#7A7A73]'
              }`}
            >
              <MinusCircle className="w-3.5 h-3.5" />
              <span>Unanswered ({summary.unanswered_count})</span>
            </button>
          </div>
        </div>

        {/* Question Review Box */}
        {currentQuestion ? (
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
            {/* Left: Detailed Card */}
            <div className="lg:col-span-8 bg-white border border-[#E7E7E3] rounded-3xl p-6 sm:p-8 space-y-6 shadow-xs">
              {/* Question Header */}
              <div className="flex flex-wrap items-center justify-between gap-3 pb-4 border-b border-[#F0EFEB]">
                <div className="flex items-center gap-2">
                  <span className="font-['Space_Grotesk'] text-base font-bold text-[#141413]">
                    Question {currentQuestion.question_order}
                  </span>
                  <span className="px-2.5 py-0.5 rounded-full text-[10px] font-mono font-bold bg-[#F0EFEB] text-[#141413]">
                    {currentQuestion.question_type}
                  </span>
                </div>

                <div className="flex items-center gap-2">
                  {currentQuestion.is_correct === true && (
                    <span className="inline-flex items-center gap-1 px-3 py-1 rounded-full text-xs font-bold font-mono bg-emerald-50 text-emerald-700 border border-emerald-200">
                      <CheckCircle2 className="w-3.5 h-3.5" />
                      <span>+{currentQuestion.marks_obtained} Marks</span>
                    </span>
                  )}
                  {currentQuestion.is_correct === false && (
                    <span className="inline-flex items-center gap-1 px-3 py-1 rounded-full text-xs font-bold font-mono bg-rose-50 text-rose-700 border border-rose-200">
                      <XCircle className="w-3.5 h-3.5" />
                      <span>-{currentQuestion.negative_marks_applied} Marks</span>
                    </span>
                  )}
                  {currentQuestion.is_attempted === false && (
                    <span className="inline-flex items-center gap-1 px-3 py-1 rounded-full text-xs font-bold font-mono bg-slate-100 text-slate-700 border border-slate-200">
                      <MinusCircle className="w-3.5 h-3.5" />
                      <span>Unanswered (0.00)</span>
                    </span>
                  )}

                  <button
                    type="button"
                    onClick={() => handleToggleBookmark(currentQuestion.question_id)}
                    className={`p-1.5 rounded-lg border transition-all cursor-pointer flex items-center gap-1 text-xs font-semibold ${
                      bookmarkedIds.includes(currentQuestion.question_id)
                        ? 'bg-[#141413] border-[#141413] text-[#FF4F17]'
                        : 'bg-[#FAF9F6] border-[#E7E7E3] text-[#8C8C85] hover:text-[#141413]'
                    }`}
                    title={
                      bookmarkedIds.includes(currentQuestion.question_id)
                        ? 'Remove bookmark'
                        : 'Bookmark question'
                    }
                  >
                    <Bookmark
                      className={`w-3.5 h-3.5 ${
                        bookmarkedIds.includes(currentQuestion.question_id) ? 'fill-current' : ''
                      }`}
                    />
                    <span className="hidden sm:inline text-[11px]">
                      {bookmarkedIds.includes(currentQuestion.question_id) ? 'Bookmarked' : 'Bookmark'}
                    </span>
                  </button>
                </div>
              </div>

              {/* Subject & Topic Tag */}
              <div className="flex items-center gap-2 font-mono text-[11px] text-[#8C8C85]">
                <span>{currentQuestion.subject_name}</span>
                {currentQuestion.topic_name && (
                  <>
                    <span>•</span>
                    <span>{currentQuestion.topic_name}</span>
                  </>
                )}
              </div>

              {/* Stimulus / Reading Comprehension Passage / DILR Caselet */}
              {currentQuestion.set_content && (
                <div className="p-4 sm:p-5 bg-[#FAF9F6] border border-[#E5E4DE] rounded-2xl max-h-[300px] overflow-y-auto">
                  <div className="flex items-center justify-between mb-2 pb-1.5 border-b border-[#EAEAE5]">
                    <span className="font-mono text-xs font-bold uppercase tracking-wider text-[#FF4F17]">
                      {currentQuestion.set_title || (currentQuestion.set_type === 'RC' ? 'Reading Comprehension Passage' : 'DILR Caselet')}
                    </span>
                    {currentQuestion.set_order && (
                      <span className="text-[11px] font-mono text-[#7A7A73]">
                        Question {currentQuestion.set_order} of set
                      </span>
                    )}
                  </div>
                  <FormattedQuestionText
                    text={currentQuestion.set_content}
                    className="font-['Plus_Jakarta_Sans'] text-xs sm:text-sm text-[#2E2E2A] leading-relaxed whitespace-pre-wrap select-text"
                  />
                </div>
              )}

              {/* Question Text */}
              <div className="text-sm sm:text-base text-[#141413] leading-relaxed whitespace-pre-line font-medium">
                <FormattedQuestionText text={currentQuestion.question_text} />
              </div>

              {/* Options Evaluation (MCQ / MSQ) */}
              {Array.isArray(currentQuestion.options) && currentQuestion.options.length > 0 && (
                <div className="space-y-3 pt-2">
                  <span className="text-[11px] font-mono text-[#8C8C85] uppercase tracking-wider block">
                    Options Evaluation
                  </span>
                  {currentQuestion.options.map((opt, oIdx) => {
                    const optKey = chrFromIdx(oIdx)
                    const optText = typeof opt === 'object' ? opt.text : opt

                    // Determine candidate selection and correctness
                    const isCandidateChoice = isOptionChosen(currentQuestion.candidate_answer, optKey, optText)
                    const isCorrectChoice = isOptionChosen(currentQuestion.correct_answer, optKey, optText)

                    let optionBg = 'bg-[#FAF9F6] border-[#EAEAE5] text-[#141413]'
                    if (isCorrectChoice) {
                      optionBg = 'bg-emerald-50/80 border-emerald-300 text-emerald-950 font-semibold'
                    } else if (isCandidateChoice && !isCorrectChoice) {
                      optionBg = 'bg-rose-50/80 border-rose-300 text-rose-950 font-semibold'
                    }

                    return (
                      <div
                        key={oIdx}
                        className={`p-3.5 rounded-2xl border flex items-start gap-3 transition-colors ${optionBg}`}
                      >
                        <span className="w-6 h-6 rounded-lg bg-white border border-[#D5D5CE] text-xs font-mono font-bold flex items-center justify-center shrink-0">
                          {optKey}
                        </span>
                        <div className="flex-1 text-xs sm:text-sm pt-0.5"><FormattedMathText text={optText} /></div>
                        <div className="shrink-0 flex items-center gap-1.5 text-[11px] font-mono">
                          {isCandidateChoice && (
                            <span className="px-2 py-0.5 rounded-md bg-white border border-[#D5D5CE] text-[#141413] text-[10px]">
                              Your Choice
                            </span>
                          )}
                          {isCorrectChoice && (
                            <span className="px-2 py-0.5 rounded-md bg-emerald-600 text-white font-bold text-[10px] flex items-center gap-1">
                              <CheckCircle2 className="w-3 h-3" />
                              <span>Correct</span>
                            </span>
                          )}
                        </div>
                      </div>
                    )
                  })}
                </div>
              )}

              {/* NAT / TITA Answer Evaluation */}
              {(currentQuestion.question_type === 'NAT' || currentQuestion.question_type === 'TITA') && (
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 p-4 rounded-2xl bg-[#FAF9F6] border border-[#EAEAE5] font-mono text-xs">
                  <div>
                    <span className="text-[#8C8C85] text-[10px] uppercase block">
                      Your Submitted Answer
                    </span>
                    <span className="font-bold text-sm text-[#141413]">
                      {currentQuestion.candidate_answer !== null &&
                      currentQuestion.candidate_answer !== undefined &&
                      currentQuestion.candidate_answer !== ''
                        ? String(currentQuestion.candidate_answer)
                        : 'Not Attempted'}
                    </span>
                  </div>
                  <div>
                    <span className="text-[#8C8C85] text-[10px] uppercase block">
                      Correct Answer / Accepted Range
                    </span>
                    <span className="font-bold text-sm text-emerald-700">
                      {formatCorrectAnswer(currentQuestion.correct_answer)}
                    </span>
                  </div>
                </div>
              )}

              {/* Solution & Explanation Box */}
              {currentQuestion.explanation && (
                <div className="rounded-2xl border border-blue-200 bg-blue-50/50 p-5 space-y-2">
                  <div className="flex items-center gap-1.5 text-xs font-bold text-blue-900 font-['Space_Grotesk'] uppercase tracking-wider">
                    <FileText className="w-4 h-4 text-blue-700" />
                    <span>Official Solution &amp; Explanation</span>
                  </div>
                  <p className="text-xs sm:text-sm text-blue-950 leading-relaxed whitespace-pre-line font-mono">
                    {currentQuestion.explanation}
                  </p>
                </div>
              )}

              {/* Question Navigation Controls */}
              <div className="flex items-center justify-between pt-4 border-t border-[#F0EFEB]">
                <button
                  type="button"
                  disabled={currentQuestionIndex === 0}
                  onClick={() => setCurrentQuestionIndex((prev) => Math.max(0, prev - 1))}
                  className="inline-flex items-center gap-1.5 px-4 py-2 rounded-full border border-[#D5D5CE] hover:border-[#141413] text-xs font-bold text-[#141413] disabled:opacity-40 cursor-pointer"
                >
                  <ChevronLeft className="w-4 h-4" />
                  <span>Previous</span>
                </button>

                <span className="text-xs font-mono text-[#8C8C85]">
                  {currentQuestionIndex + 1} of {filteredQuestions.length}
                </span>

                <button
                  type="button"
                  disabled={currentQuestionIndex >= filteredQuestions.length - 1}
                  onClick={() => setCurrentQuestionIndex((prev) => Math.min(filteredQuestions.length - 1, prev + 1))}
                  className="inline-flex items-center gap-1.5 px-4 py-2 rounded-full border border-[#D5D5CE] hover:border-[#141413] text-xs font-bold text-[#141413] disabled:opacity-40 cursor-pointer"
                >
                  <span>Next</span>
                  <ChevronRight className="w-4 h-4" />
                </button>
              </div>
            </div>

            {/* Right: Review Palette Grid */}
            <div className="lg:col-span-4 bg-white border border-[#E7E7E3] rounded-3xl p-5 sm:p-6 space-y-4">
              <div className="flex items-center justify-between pb-3 border-b border-[#F0EFEB]">
                <span className="font-['Space_Grotesk'] text-sm font-bold text-[#141413]">
                  Review Palette
                </span>
                <span className="font-mono text-xs text-[#8C8C85]">
                  {filteredQuestions.length} Questions
                </span>
              </div>

              {/* Palette Legend */}
              <div className="grid grid-cols-3 gap-2 text-[10px] font-mono pb-2 border-b border-[#F0EFEB]">
                <div className="flex items-center gap-1.5">
                  <span className="w-3 h-3 rounded-full bg-emerald-600 shrink-0" />
                  <span>Correct</span>
                </div>
                <div className="flex items-center gap-1.5">
                  <span className="w-3 h-3 rounded-full bg-rose-600 shrink-0" />
                  <span>Incorrect</span>
                </div>
                <div className="flex items-center gap-1.5">
                  <span className="w-3 h-3 rounded-full bg-slate-300 shrink-0" />
                  <span>Unanswered</span>
                </div>
              </div>

              {/* Number Buttons Grid */}
              <div className="grid grid-cols-5 gap-2 max-h-[50vh] overflow-y-auto pr-1">
                {filteredQuestions.map((q, idx) => {
                  let btnBg = 'bg-slate-100 text-slate-700 hover:bg-slate-200'
                  if (q.is_correct === true) {
                    btnBg = 'bg-emerald-600 text-white hover:bg-emerald-700'
                  } else if (q.is_correct === false) {
                    btnBg = 'bg-rose-600 text-white hover:bg-rose-700'
                  }

                  const isSelected = idx === currentQuestionIndex
                  const ringClass = isSelected ? 'ring-2 ring-[#141413] ring-offset-2' : ''

                  return (
                    <button
                      key={q.question_id}
                      type="button"
                      onClick={() => setCurrentQuestionIndex(idx)}
                      className={`h-9 rounded-xl font-mono text-xs font-bold transition-all cursor-pointer flex items-center justify-center ${btnBg} ${ringClass}`}
                    >
                      {q.question_order}
                    </button>
                  )
                })}
              </div>
            </div>
          </div>
        ) : (
          <div className="bg-white border border-[#E7E7E3] rounded-3xl p-12 text-center text-[#8C8C85]">
            No questions match the selected filter.
          </div>
        )}
      </div>
    </div>
  )
}

function chrFromIdx(idx) {
  return String.fromCharCode(65 + idx)
}

function isOptionChosen(answer, key, text) {
  if (answer === null || answer === undefined) return false
  if (Array.isArray(answer)) {
    return answer.some(
      (item) =>
        String(item).trim().toUpperCase() === key.toUpperCase() ||
        String(item).trim().toLowerCase() === String(text).trim().toLowerCase()
    )
  }
  const ansStr = String(answer).trim()
  return (
    ansStr.toUpperCase() === key.toUpperCase() ||
    ansStr.toLowerCase() === String(text).trim().toLowerCase()
  )
}

function formatCorrectAnswer(correctAnswer) {
  if (correctAnswer === null || correctAnswer === undefined) return 'N/A'
  if (typeof correctAnswer === 'object') {
    if ('min' in correctAnswer && 'max' in correctAnswer) {
      return `${correctAnswer.min} to ${correctAnswer.max}`
    }
    if ('value' in correctAnswer && 'tolerance' in correctAnswer) {
      return `${correctAnswer.value} (±${correctAnswer.tolerance})`
    }
  }
  return String(correctAnswer)
}

